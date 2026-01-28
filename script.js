document.addEventListener('DOMContentLoaded', () => {
    // 1. Text Animation Logic (Scroll Observer)
    const options = {
        root: null,
        rootMargin: '0px',
        threshold: 0.1 // 10% visible
    };

    const animateElements = document.querySelectorAll('.animate-text, .logo-container');

    const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                // Optional: Stop observing once animated if we don't want replay
                // observer.unobserve(entry.target);
            } else {
                // If we want re-animation when scrolling back up
                entry.target.classList.remove('visible');
            }
        });
    }, options);

    animateElements.forEach(el => observer.observe(el));


    // 2. Music Toggle Logic
    const musicBtn = document.getElementById('music-toggle');
    const audio = document.getElementById('bg-music');
    let isPlaying = false;

    musicBtn.addEventListener('click', () => {
        if (isPlaying) {
            audio.pause();
            musicBtn.innerHTML = '<span>🎵 Activar Música</span>';
            isPlaying = false;
        } else {
            audio.play().then(() => {
                musicBtn.innerHTML = '<span>🔇 Pausar Música</span>';
                isPlaying = true;
            }).catch(e => {
                console.log("Auto-play blocked?", e);
            });
        }
    });

    // Auto-play attempt on scroll? (Usually blocked by browsers)
    // Better to let user click button. 

    // Smooth scroll for anchor links if we had them
});
