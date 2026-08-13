document.addEventListener('DOMContentLoaded', () => {
    console.log("Stock visualizer loaded.");

    // Theme toggling functionality
    const toggleThemeButton = document.getElementById('toggle-theme');
    const body = document.body;

    function toggleTheme() {
        body.classList.toggle('dark');
        body.classList.toggle('light');
        
        // Update theme icon
        const themeIcon = toggleThemeButton.querySelector('i');
        if (body.classList.contains('dark')) {
            themeIcon.classList.remove('fa-moon');
            themeIcon.classList.add('fa-sun');
        } else {
            themeIcon.classList.remove('fa-sun');
            themeIcon.classList.add('fa-moon');
        }

        // Save theme preference
        localStorage.setItem('theme', body.classList.contains('dark') ? 'dark' : 'light');
    }

    toggleThemeButton.addEventListener('click', toggleTheme);

    // Load saved theme preference
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        body.classList.remove('light', 'dark');
        body.classList.add(savedTheme);
        if (savedTheme === 'dark') {
            const themeIcon = toggleThemeButton.querySelector('i');
            themeIcon.classList.remove('fa-moon');
            themeIcon.classList.add('fa-sun');
        }
    }

    // Function to adjust Dash app layout
    function adjustDashLayout() {
        const dashContainer = document.getElementById('dash-container');
        if (dashContainer && window.dash_app && window.dash_app.renderer) {
            window.dash_app.renderer.forceUpdate();
        }
    }

    // Create a ResizeObserver to watch for changes in the dash-container size
    const resizeObserver = new ResizeObserver(entries => {
        for (let entry of entries) {
            if (entry.target.id === 'dash-container') {
                adjustDashLayout();
            }
        }
    });

    // Start observing the dash-container
    const dashContainer = document.getElementById('dash-container');
    if (dashContainer) {
        resizeObserver.observe(dashContainer);
    }

    // Call adjustDashLayout on load and resize
    adjustDashLayout();
    window.addEventListener('resize', adjustDashLayout);

    // Make the dash-container resizable
    let isResizing = false;
    let lastDownX, lastDownY;

    dashContainer.addEventListener('mousedown', (e) => {
        isResizing = true;
        lastDownX = e.clientX;
        lastDownY = e.clientY;
    });

    document.addEventListener('mousemove', (e) => {
        if (!isResizing) return;
        const width = dashContainer.offsetWidth + (e.clientX - lastDownX);
        const height = dashContainer.offsetHeight + (e.clientY - lastDownY);
        dashContainer.style.width = width + 'px';
        dashContainer.style.height = height + 'px';
        lastDownX = e.clientX;
        lastDownY = e.clientY;
        adjustDashLayout();
    });

    document.addEventListener('mouseup', () => {
        isResizing = false;
    });
});