/* Light mode by default; persists user choice in localStorage */
(function () {
  var root = document.documentElement;
  var saved = null;
  try { saved = localStorage.getItem('theme'); } catch (e) {}
  var theme = saved === 'dark' ? 'dark' : 'light';
  root.setAttribute('data-theme', theme);

  function updateButton(btn) {
    if (!btn) return;
    var isDark = root.getAttribute('data-theme') === 'dark';
    btn.textContent = isDark ? '☀' : '☾';
    btn.setAttribute('aria-label', isDark ? 'Switch to light mode' : 'Switch to dark mode');
    btn.setAttribute('title', isDark ? 'Switch to light mode' : 'Switch to dark mode');
  }

  document.addEventListener('DOMContentLoaded', function () {
    var btn = document.getElementById('theme-toggle');
    updateButton(btn);
    if (btn) {
      btn.addEventListener('click', function () {
        var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        root.setAttribute('data-theme', next);
        try { localStorage.setItem('theme', next); } catch (e) {}
        updateButton(btn);
      });
    }

    // Blog tag filtering
    var filterBtns = document.querySelectorAll('[data-filter-tag]');
    var postRows = document.querySelectorAll('[data-post-tags]');
    if (filterBtns.length && postRows.length) {
      filterBtns.forEach(function (b) {
        b.addEventListener('click', function () {
          var tag = b.getAttribute('data-filter-tag');
          filterBtns.forEach(function (x) { x.classList.toggle('active', x === b); });
          postRows.forEach(function (row) {
            if (tag === 'all') {
              row.hidden = false;
            } else {
              var tags = (row.getAttribute('data-post-tags') || '').split(',');
              row.hidden = tags.indexOf(tag) === -1;
            }
          });
        });
      });
    }

    // Research category filtering
    var catBtns = document.querySelectorAll('[data-filter-cat]');
    var groups = document.querySelectorAll('[data-research-cat]');
    if (catBtns.length && groups.length) {
      catBtns.forEach(function (b) {
        b.addEventListener('click', function () {
          var cat = b.getAttribute('data-filter-cat');
          catBtns.forEach(function (x) { x.classList.toggle('active', x === b); });
          groups.forEach(function (g) {
            g.hidden = cat !== 'all' && g.getAttribute('data-research-cat') !== cat;
          });
        });
      });
    }
  });
})();
