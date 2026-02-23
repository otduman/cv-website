/* =============================================
   CV WEBSITE — JavaScript
   Floating Parallax · Scroll Reveal · Nav
   ============================================= */

(function () {
    'use strict';

    // ——— DOM REFS ———
    const nav = document.getElementById('nav');
    const hamburger = document.getElementById('hamburger');
    const navLinks = document.querySelector('.nav__links');
    const navAnchors = document.querySelectorAll('.nav__link');
    const reveals = document.querySelectorAll('.reveal');
    const parallaxLayers = document.querySelectorAll('.parallax-bg');
    const sections = document.querySelectorAll('section[id]');

    // ——— CURSOR GLOW ———
    const cursorGlow = document.createElement('div');
    cursorGlow.classList.add('cursor-glow');
    document.body.appendChild(cursorGlow);

    document.addEventListener('mousemove', (e) => {
        cursorGlow.style.left = e.clientX + 'px';
        cursorGlow.style.top = e.clientY + 'px';
    });

    // ——— MOBILE NAV TOGGLE ———
    hamburger.addEventListener('click', () => {
        hamburger.classList.toggle('active');
        navLinks.classList.toggle('open');
    });

    // Close mobile nav on link click
    navAnchors.forEach((anchor) => {
        anchor.addEventListener('click', () => {
            hamburger.classList.remove('active');
            navLinks.classList.remove('open');
        });
    });

    // ——— FLOATING PARALLAX ELEMENTS ———
    const floatingShapes = [
        // Hero section — bold, prominent
        { section: '#hero', type: 'ring', size: 80, x: 8, y: 20, speed: -0.35, rotation: 15, color: 'teal', opacity: 0.15 },
        { section: '#hero', type: 'ring', size: 50, x: 85, y: 65, speed: -0.2, rotation: -30, color: 'violet', opacity: 0.12 },
        { section: '#hero', type: 'dot', size: 8, x: 15, y: 70, speed: -0.45, color: 'teal', opacity: 0.4 },
        { section: '#hero', type: 'dot', size: 5, x: 90, y: 25, speed: -0.3, color: 'violet', opacity: 0.35 },
        { section: '#hero', type: 'dot', size: 6, x: 75, y: 80, speed: -0.5, color: 'teal', opacity: 0.3 },
        { section: '#hero', type: 'cross', size: 20, x: 92, y: 15, speed: -0.25, rotation: 45, color: 'teal', opacity: 0.12 },
        { section: '#hero', type: 'cross', size: 14, x: 5, y: 50, speed: -0.4, rotation: 20, color: 'violet', opacity: 0.1 },
        { section: '#hero', type: 'triangle', size: 30, x: 20, y: 85, speed: -0.3, rotation: 10, color: 'violet', opacity: 0.08 },
        { section: '#hero', type: 'line', size: 60, x: 70, y: 10, speed: -0.15, rotation: -25, color: 'teal', opacity: 0.1 },

        // Education
        { section: '#education', type: 'ring', size: 60, x: 90, y: 30, speed: -0.3, rotation: 20, color: 'teal', opacity: 0.1 },
        { section: '#education', type: 'dot', size: 7, x: 5, y: 50, speed: -0.45, color: 'violet', opacity: 0.3 },
        { section: '#education', type: 'dot', size: 4, x: 80, y: 75, speed: -0.35, color: 'teal', opacity: 0.25 },
        { section: '#education', type: 'cross', size: 16, x: 15, y: 20, speed: -0.2, rotation: 30, color: 'teal', opacity: 0.08 },
        { section: '#education', type: 'triangle', size: 22, x: 95, y: 80, speed: -0.25, rotation: -15, color: 'violet', opacity: 0.07 },

        // Experience
        { section: '#experience', type: 'ring', size: 45, x: 5, y: 40, speed: -0.2, rotation: -10, color: 'violet', opacity: 0.1 },
        { section: '#experience', type: 'dot', size: 6, x: 92, y: 25, speed: -0.4, color: 'teal', opacity: 0.3 },
        { section: '#experience', type: 'dot', size: 5, x: 50, y: 80, speed: -0.5, color: 'violet', opacity: 0.2 },
        { section: '#experience', type: 'line', size: 50, x: 85, y: 70, speed: -0.15, rotation: 35, color: 'violet', opacity: 0.08 },
        { section: '#experience', type: 'cross', size: 12, x: 10, y: 85, speed: -0.3, rotation: 45, color: 'teal', opacity: 0.1 },

        // Projects
        { section: '#projects', type: 'ring', size: 70, x: 88, y: 20, speed: -0.25, rotation: 25, color: 'teal', opacity: 0.08 },
        { section: '#projects', type: 'ring', size: 35, x: 3, y: 70, speed: -0.35, rotation: -40, color: 'violet', opacity: 0.1 },
        { section: '#projects', type: 'dot', size: 7, x: 95, y: 60, speed: -0.45, color: 'violet', opacity: 0.25 },
        { section: '#projects', type: 'dot', size: 4, x: 10, y: 30, speed: -0.5, color: 'teal', opacity: 0.3 },
        { section: '#projects', type: 'triangle', size: 25, x: 50, y: 5, speed: -0.2, rotation: 60, color: 'teal', opacity: 0.06 },

        // Skills
        { section: '#skills', type: 'ring', size: 55, x: 92, y: 50, speed: -0.3, rotation: 15, color: 'violet', opacity: 0.1 },
        { section: '#skills', type: 'dot', size: 6, x: 8, y: 35, speed: -0.4, color: 'teal', opacity: 0.3 },
        { section: '#skills', type: 'dot', size: 5, x: 60, y: 90, speed: -0.35, color: 'violet', opacity: 0.2 },
        { section: '#skills', type: 'cross', size: 18, x: 3, y: 75, speed: -0.2, rotation: -20, color: 'teal', opacity: 0.08 },
        { section: '#skills', type: 'line', size: 45, x: 75, y: 15, speed: -0.15, rotation: 50, color: 'violet', opacity: 0.07 },

        // Contact
        { section: '#contact', type: 'ring', size: 40, x: 10, y: 30, speed: -0.25, rotation: -20, color: 'teal', opacity: 0.1 },
        { section: '#contact', type: 'dot', size: 5, x: 85, y: 50, speed: -0.4, color: 'violet', opacity: 0.25 },
        { section: '#contact', type: 'dot', size: 4, x: 30, y: 80, speed: -0.5, color: 'teal', opacity: 0.2 },
    ];

    const floatingElements = [];

    function createFloatingElements() {
        floatingShapes.forEach((shape) => {
            const sectionEl = document.querySelector(shape.section);
            if (!sectionEl) return;

            const el = document.createElement('div');
            el.classList.add('floating-shape', `floating-shape--${shape.type}`);

            // Size
            el.style.width = shape.size + 'px';
            el.style.height = shape.type === 'line' ? '2px' : shape.size + 'px';

            // Position (percentage-based within the section)
            el.style.left = shape.x + '%';
            el.style.top = shape.y + '%';

            // Color
            const tealColor = 'rgba(0, 212, 170, ' + shape.opacity + ')';
            const violetColor = 'rgba(124, 92, 252, ' + shape.opacity + ')';
            const color = shape.color === 'teal' ? tealColor : violetColor;

            if (shape.type === 'ring') {
                el.style.border = '1.5px solid ' + color;
            } else if (shape.type === 'dot') {
                el.style.background = color;
                el.style.boxShadow = '0 0 ' + (shape.size * 2) + 'px ' + color;
            } else if (shape.type === 'cross') {
                el.style.setProperty('--cross-color', color);
            } else if (shape.type === 'line') {
                el.style.background = 'linear-gradient(90deg, transparent, ' + color + ', transparent)';
            } else if (shape.type === 'triangle') {
                el.style.borderLeft = (shape.size / 2) + 'px solid transparent';
                el.style.borderRight = (shape.size / 2) + 'px solid transparent';
                el.style.borderBottom = shape.size + 'px solid ' + color;
                el.style.width = '0';
                el.style.height = '0';
                el.style.background = 'none';
            }

            // Initial rotation
            const baseRotation = shape.rotation || 0;
            el.style.transform = `rotate(${baseRotation}deg)`;

            sectionEl.appendChild(el);

            floatingElements.push({
                el,
                speed: shape.speed,
                baseRotation: baseRotation,
                rotationSpeed: (shape.speed * 15), // slow spin
                section: sectionEl,
            });
        });
    }

    // ——— SCROLLED NAV ———
    let ticking = false;

    function onScroll() {
        if (!ticking) {
            requestAnimationFrame(() => {
                handleNavScroll();
                handleParallax();
                handleFloatingParallax();
                handleActiveNav();
                ticking = false;
            });
            ticking = true;
        }
    }

    function handleNavScroll() {
        if (window.scrollY > 50) {
            nav.classList.add('nav--scrolled');
        } else {
            nav.classList.remove('nav--scrolled');
        }
    }

    // ——— BACKGROUND GRADIENT PARALLAX ———
    function handleParallax() {
        const scrollY = window.scrollY;

        parallaxLayers.forEach((layer) => {
            const speed = parseFloat(layer.dataset.speed) || 0.1;
            const parent = layer.closest('.parallax-container');
            if (!parent) return;

            const rect = parent.getBoundingClientRect();
            const parentTop = rect.top + scrollY;
            const relativeScroll = scrollY - parentTop;

            if (rect.bottom > -200 && rect.top < window.innerHeight + 200) {
                const yOffset = relativeScroll * speed;
                layer.style.transform = `translate3d(0, ${yOffset}px, 0)`;
            }
        });
    }

    // ——— FLOATING ELEMENTS PARALLAX ———
    function handleFloatingParallax() {
        const scrollY = window.scrollY;

        floatingElements.forEach((item) => {
            const rect = item.section.getBoundingClientRect();

            // Only animate when section is in/near viewport
            if (rect.bottom > -300 && rect.top < window.innerHeight + 300) {
                const sectionTop = rect.top + scrollY;
                const relativeScroll = scrollY - sectionTop;
                const yOffset = relativeScroll * item.speed;
                const rotation = item.baseRotation + (relativeScroll * item.rotationSpeed * 0.01);

                item.el.style.transform = `translate3d(0, ${yOffset}px, 0) rotate(${rotation}deg)`;
            }
        });
    }

    // ——— ACTIVE NAV LINK ———
    function handleActiveNav() {
        const scrollPos = window.scrollY + window.innerHeight / 3;

        sections.forEach((section) => {
            const top = section.offsetTop;
            const bottom = top + section.offsetHeight;
            const id = section.getAttribute('id');

            const link = document.querySelector(`.nav__link[href="#${id}"]`);
            if (!link) return;

            if (scrollPos >= top && scrollPos < bottom) {
                navAnchors.forEach((a) => a.classList.remove('nav__link--active'));
                link.classList.add('nav__link--active');
            }
        });
    }

    window.addEventListener('scroll', onScroll, { passive: true });

    // ——— SCROLL REVEAL (Intersection Observer) ———
    const revealObserver = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('reveal--visible');
                }
            });
        },
        {
            threshold: 0.1,
            rootMargin: '0px 0px -60px 0px',
        }
    );

    reveals.forEach((el) => revealObserver.observe(el));

    // ——— INITIAL CALLS ———
    createFloatingElements();
    handleNavScroll();
    handleParallax();
    handleFloatingParallax();

    // ——— SMOOTH SCROLL POLYFILL (for older browsers) ———
    document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
        anchor.addEventListener('click', function (e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
})();
