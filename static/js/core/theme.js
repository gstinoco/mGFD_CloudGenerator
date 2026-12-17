/*
theme.js — Theme toggle and persistence logic

Overview:
    Synchronizes the theme toggle icon with the active Light/Dark state,
    persists theme choices in localStorage, and notifies canvas/chart views
    via the 'themechange' custom event.

Public API:
    None (Event-driven DOM interactions)

Credits:
    All the codes presented below were developed by:
        Dr. Gerardo Tinoco-Guerrero
        Dr. Francisco Javier Domínguez-Mota
        Dr. José Alberto Guzmán-Torres
        Universidad Michoacana de San Nicolás de Hidalgo
        gerardo.tinoco@umich.mx

    With the funding of:
        Secretary of Science, Humanities, Technology and Innovation, SECIHTI (Secretaria de Ciencia, Humanidades, Tecnología e Innovación). México.
        Coordination of Scientific Research, CIC-UMSNH (Coordinación de la Investigación Científica de la Universidad Michoacana de San Nicolás de Hidalgo, CIC-UMSNH). México.
        Aula CIMNE-Morelia. México.
        SIIIA MATH: Soluciones en Ingeniería. México.

Date:
    August, 2025.
Last Modification:
    December, 2026.
*/

document.addEventListener('DOMContentLoaded', () => {                                                                                    // Bind listener once DOM is parsed
    const themeToggle       = document.getElementById('theme-toggle');                                                                 // Get toggle button element
    const prefersDarkScheme = window.matchMedia('(prefers-color-scheme: dark)');                                                       // Query OS color preference

    /*
    updateIcon
    Update the theme toggle button icon for the active theme.

    Input:
        theme       string          Active theme name ('dark' or 'light').

    Output:
        None
    */
    function updateIcon(theme) {
        if (!themeToggle) return;                                                                                                      // Guard missing toggle button
        const icon = themeToggle.querySelector('i');                                                                                   // Locate FontAwesome icon node
        if (!icon) return;                                                                                                             // Guard missing icon child
        if (theme === 'dark') {                                                                                                        // Dark mode shows sun icon
            icon.classList.remove('fa-moon');                                                                                          // Remove moon glyph
            icon.classList.add('fa-sun');                                                                                              // Show sun glyph
        } else {                                                                                                                       // Light mode shows moon icon
            icon.classList.remove('fa-sun');                                                                                           // Remove sun glyph
            icon.classList.add('fa-moon');                                                                                             // Show moon glyph
        }
    }

    const savedTheme   = localStorage.getItem('theme');                                                                                // Read persisted theme preference
    const initialTheme = (savedTheme === 'dark' || (!savedTheme && prefersDarkScheme.matches)) ? 'dark' : 'light';                     // Resolve initial theme

    document.documentElement.setAttribute('data-theme', initialTheme);                                                                 // Sync data-theme attribute
    document.documentElement.classList.toggle('dark', initialTheme === 'dark');                                                        // Sync Tailwind dark class
    updateIcon(initialTheme);                                                                                                          // Sync toggle button icon

    if (themeToggle) {                                                                                                                 // Attach click handler when button exists
        themeToggle.addEventListener('click', () => {                                                                                  // Toggle between light and dark themes
            const isDark   = document.documentElement.getAttribute('data-theme') === 'dark';                                           // Read active state
            const newTheme = isDark ? 'light' : 'dark';                                                                                // Compute opposite theme

            document.documentElement.setAttribute('data-theme', newTheme);                                                             // Update DOM attribute
            document.documentElement.classList.toggle('dark', newTheme === 'dark');                                                    // Update Tailwind dark class
            localStorage.setItem('theme', newTheme);                                                                                   // Persist user choice
            updateIcon(newTheme);                                                                                                      // Update toggle button icon

            window.dispatchEvent(new CustomEvent('themechange', { detail: { theme: newTheme } }));                                     // Notify canvas and chart listeners
        });
    }
});
