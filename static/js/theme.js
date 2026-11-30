/**
 * e-Samanvay Theme Toggle
 * Handles light/dark theme switching and persistence.
 * This script runs BEFORE page renders to prevent flash.
 */

(function () {
  'use strict';

  const THEME_KEY = 'esaManvay_theme';
  const LIGHT = 'light';
  const DARK = 'dark';

  /**
   * Apply theme to the document element.
   */
  function applyTheme(theme) {
    if (theme === DARK) {
      document.documentElement.setAttribute('data-theme', 'dark');
    } else {
      document.documentElement.removeAttribute('data-theme');
    }
  }

  /**
   * Save theme to localStorage.
   */
  function saveTheme(theme) {
    try {
      localStorage.setItem(THEME_KEY, theme);
    } catch (e) {}
  }

  /**
   * Load saved theme (default: light).
   */
  function loadTheme() {
    try {
      return localStorage.getItem(THEME_KEY) || LIGHT;
    } catch (e) {
      return LIGHT;
    }
  }

  /**
   * Toggle theme.
   */
  function toggleTheme() {
    const current = loadTheme();
    const next = current === LIGHT ? DARK : LIGHT;
    saveTheme(next);
    applyTheme(next);
    updateToggleButtons(next);
  }

  /**
   * Update all toggle buttons to reflect the current theme.
   */
  function updateToggleButtons(theme) {
    const buttons = document.querySelectorAll('.theme-toggle');
    buttons.forEach(function (btn) {
      const label = btn.querySelector('.theme-label');
      if (label) {
        label.textContent = theme === DARK ? 'Light Mode' : 'Dark Mode';
      }
      btn.setAttribute('aria-label', theme === DARK ? 'Switch to light mode' : 'Switch to dark mode');
      btn.setAttribute('title', theme === DARK ? 'Switch to light mode' : 'Switch to dark mode');
    });
  }

  // Apply theme immediately to avoid flash
  var savedTheme = loadTheme();
  applyTheme(savedTheme);

  // After DOM is ready, wire up buttons
  document.addEventListener('DOMContentLoaded', function () {
    updateToggleButtons(loadTheme());

    document.querySelectorAll('.theme-toggle').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        toggleTheme();
      });
    });
  });

  // Expose globally
  window.esaManvayTheme = { toggle: toggleTheme, load: loadTheme };
})();
