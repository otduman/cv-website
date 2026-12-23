"""Frames to a video for the site.  blender -b --factory-startup -P 3d/encode.py -- FRAMES_DIR OUT.mp4 FPS QUALITY WIDTH HEIGHT"""
import bpy, os, struct, sys
src, out, fps, quality, W, H = sys.argv[sys.argv.index('--') + 1:]; files = sorted(f for f in os.listdir(src) if f.endswith('.png'))
sc = bpy.context.scene; ed = sc.sequence_editor_create(); strips = ed.strips
st = strips.new_image('frames', os.path.join(src, files[0]), 1, 1)
for f in files[1:]: st.elements.append(f)
st.frame_final_duration = len(files); st.transform.scale_x = st.transform.scale_y = int(W) / st.elements[0].orig_width if st.elements[0].orig_width else 1
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = int(W), int(H), 100, int(fps); sc.frame_start, sc.frame_end = 1, len(files)
sc.view_settings.view_transform = 'Standard'; sc.sequencer_colorspace_settings.name = 'sRGB'
if hasattr(r.image_settings, 'media_type'): r.image_settings.media_type = 'VIDEO'
r.image_settings.file_format = 'FFMPEG'; f = r.ffmpeg; f.format = 'MPEG4'; f.codec = 'H264'; f.constant_rate_factor = quality; f.ffmpeg_preset = 'BEST'; f.gopsize = len(files); f.audio_codec = 'NONE'
r.filepath = out; bpy.ops.render.render(animation=True)


def index_first(path):
    """Blender writes the index last, which makes a browser fetch the whole file before it can start. Move it to the front."""
    data = open(path, 'rb').read(); boxes, i = {}, 0
    while i < len(data): size = struct.unpack('>I', data[i:i + 4])[0]; boxes[data[i + 4:i + 8]] = data[i:i + size]; i += size
    index = bytearray(boxes[b'moov']); at = index.find(b'stco')
    while at > 0:                              # every stored position moves by the length of the index, less the dropped 'free' box
        n = struct.unpack('>I', index[at + 8:at + 12])[0]; shift = len(index) - len(boxes.get(b'free', b''))
        for k in range(at + 12, at + 12 + 4 * n, 4): index[k:k + 4] = struct.pack('>I', struct.unpack('>I', index[k:k + 4])[0] + shift)
        at = index.find(b'stco', at + 12 + 4 * n)
    open(path, 'wb').write(boxes[b'ftyp'] + bytes(index) + boxes[b'mdat'])


index_first(out)
