const API_BASE = "";

document.addEventListener("DOMContentLoaded", () => {
  setupMobileNavigation();

  const page = document.body.dataset.page;

  if (page === "discover") {
    loadCatalogue();
    setupCatalogueControls();
  } else if (page === "movie") {
    loadMovieDetails();
  } else if (page === "watchlist") {
    loadWatchlist();
  }
});

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    credentials: "include",
    headers: {
      Accept: "application/json",
      ...options.headers,
    },
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.error || `Request failed: ${response.status}`);
  }

  return data;
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => {
    const entities = {
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    };
    return entities[character];
  });
}

function setupMobileNavigation() {
  const menuButton = document.querySelector(".mobile-menu");
  const navigation = document.querySelector(".main-nav");

  if (!menuButton || !navigation) return;

  menuButton.addEventListener("click", () => {
    const isOpen = navigation.classList.toggle("open");
    menuButton.setAttribute("aria-expanded", String(isOpen));
  });

  navigation.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      navigation.classList.remove("open");
      menuButton.setAttribute("aria-expanded", "false");
    });
  });
}

function showMessage(message, type = "success") {
  const container = document.getElementById("status-message");
  if (!container) return;

  container.innerHTML = "";

  const paragraph = document.createElement("p");
  paragraph.className = `flash-message ${type}`;
  paragraph.textContent = message;
  container.appendChild(paragraph);
}

function posterGraphic(movie) {
  const graphics = {
    "poster-horizon": `
      <div class="graphic-sun"></div>
      <div class="graphic-ring"></div>
      <div class="graphic-ridge"></div>`,
    "poster-velvet": `
      <div class="graphic-moon"></div>
      <div class="graphic-arch"></div>
      <div class="graphic-shadow"></div>`,
    "poster-neon": `
      <div class="graphic-neon"></div>
      <div class="graphic-tower"></div>
      <div class="graphic-road"></div>`,
  };

  return (
    graphics[movie.art] ||
    `
    <div class="graphic-orb"></div>
    <div class="graphic-horizon"></div>
    <div class="graphic-stars">✦　·　✧</div>`
  );
}

function movieCard(movie, index) {
  const saved = movie.watchlisted;

  return `
    <article class="movie-card">
      <a class="movie-card-link" href="movie.html?id=${movie.id}">
        <div class="poster ${escapeHtml(movie.art)}">
          <span class="poster-tag">${escapeHtml(movie.tag)}</span>
          <div class="poster-graphic">${posterGraphic(movie)}</div>
          <span class="poster-number">${String(index + 1).padStart(2, "0")}</span>
          <span class="poster-wordmark">${escapeHtml(movie.title)}</span>
        </div>
        <div class="movie-info">
          <div class="movie-title-row">
            <h3>${escapeHtml(movie.title)}</h3>
            <span class="rating">★ ${Number(movie.rating).toFixed(1)}</span>
          </div>
          <p>${movie.year} <span class="meta-dot">·</span>
            ${escapeHtml(movie.genre)}</p>
        </div>
      </a>
      <button class="watchlist-button" type="button"
              data-movie-id="${movie.id}"
              data-watchlisted="${saved}">
        ${saved ? "✓ In your watchlist" : "+ Add to watchlist"}
      </button>
    </article>`;
}

async function loadCatalogue(query = "", genre = "") {
  const grid = document.getElementById("movie-grid");
  if (!grid) return;

  grid.innerHTML = '<p class="page-intro">Loading your movies...</p>';

  try {
    const parameters = new URLSearchParams();

    if (query) parameters.set("q", query);
    if (genre) parameters.set("genre", genre);

    const suffix = parameters.toString();
    const [data, watchlistData] = await Promise.all([
      apiRequest(`/api/movies${suffix ? `?${suffix}` : ""}`),
      apiRequest("/api/watchlist"),
    ]);

    const watchlistedIds = new Set(
      watchlistData.movies.map((movie) => movie.id),
    );

    data.movies.forEach((movie) => {
      movie.watchlisted = watchlistedIds.has(movie.id);
    });

    grid.innerHTML = "";

    if (data.movies.length === 0) {
      grid.innerHTML = `
        <div class="empty-state">
          <span class="empty-symbol">⌕</span>
          <h3>No movies found</h3>
          <p>Try another title or choose a different genre.</p>
        </div>`;
    } else {
      grid.innerHTML = data.movies.map(movieCard).join("");
    }

    document.getElementById("movie-count").textContent =
      `${data.count} movies found`;

    document.getElementById("hero-count").textContent =
      `${data.count} films matching your radar.`;

    const genreFilter = document.getElementById("genre-filter");
    const selectedGenre = genreFilter.value;

    genreFilter.innerHTML = '<option value="">All genres</option>';

    data.genres.forEach((item) => {
      const option = document.createElement("option");
      option.value = item;
      option.textContent = item;
      genreFilter.appendChild(option);
    });

    genreFilter.value = selectedGenre;

    grid.querySelectorAll(".watchlist-button").forEach((button) => {
      button.addEventListener("click", () => {
        toggleWatchlist(button);
      });
    });
  } catch (error) {
    grid.innerHTML = "";
    showMessage(`Could not load movies: ${error.message}`, "error");
  }
}

function setupCatalogueControls() {
  const form = document.getElementById("movie-search");
  const searchInput = document.getElementById("search-input");
  const genreFilter = document.getElementById("genre-filter");
  const clearButton = document.getElementById("clear-filters");

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    loadCatalogue(searchInput.value.trim(), genreFilter.value);
  });

  genreFilter.addEventListener("change", () => {
    loadCatalogue(searchInput.value.trim(), genreFilter.value);
  });

  clearButton.addEventListener("click", () => {
    searchInput.value = "";
    genreFilter.value = "";
    loadCatalogue();
  });
}

async function toggleWatchlist(button) {
  const movieId = button.dataset.movieId;
  const currentlySaved = button.dataset.watchlisted === "true";

  button.disabled = true;

  try {
    const result = await apiRequest(`/api/watchlist/${movieId}`, {
      method: currentlySaved ? "DELETE" : "POST",
    });

    const isSaved = result.movie.watchlisted;
    button.dataset.watchlisted = String(isSaved);
    button.textContent = isSaved ? "✓ In your watchlist" : "+ Add to watchlist";

    showMessage(result.message);
  } catch (error) {
    showMessage(`Watchlist update failed: ${error.message}`, "error");
  } finally {
    button.disabled = false;
  }
}

async function loadMovieDetails() {
  const container = document.getElementById("movie-detail");
  const movieId = new URLSearchParams(window.location.search).get("id");

  if (!movieId || !/^\d+$/.test(movieId)) {
    container.innerHTML = `
      <div class="empty-state">
        <h3>Invalid movie</h3>
        <p>Choose a movie from the discovery page.</p>
        <a class="button button-primary" href="index.html">
          Back to discover
        </a>
      </div>`;
    return;
  }

  try {
    const [data, watchlistData] = await Promise.all([
      apiRequest(`/api/movies/${movieId}`),
      apiRequest("/api/watchlist"),
    ]);

    const movie = data.movie;

    movie.watchlisted = watchlistData.movies.some(
      (savedMovie) => savedMovie.id === movie.id,
    );

    document.title = `${movie.title} — ReelRadar`;

    container.innerHTML = `
      <section class="detail-layout">
        <div class="detail-poster poster ${escapeHtml(movie.art)}">
          <span class="poster-tag">${escapeHtml(movie.tag)}</span>
          <div class="poster-graphic">${posterGraphic(movie)}</div>
          <span class="poster-wordmark">${escapeHtml(movie.title)}</span>
        </div>

        <div class="detail-copy">
          <div class="eyebrow">
            <span class="eyebrow-line"></span> MOVIE PROFILE
          </div>
          <h1>${escapeHtml(movie.title)}</h1>
          <div class="detail-meta">
            <span>${movie.year}</span>
            <span>${escapeHtml(movie.genre)}</span>
            <span class="rating">★ ${Number(movie.rating).toFixed(1)}</span>
          </div>
          <p class="detail-description">
            ${escapeHtml(movie.description)}
          </p>
          <button class="button button-primary" id="detail-watchlist"
                  type="button" data-movie-id="${movie.id}"
                  data-watchlisted="${movie.watchlisted}">
            ${
              movie.watchlisted ?
                "✓ Remove from watchlist"
              :  "+ Add to watchlist"
            }
          </button>
        </div>
      </section>`;

    const button = document.getElementById("detail-watchlist");

    button.addEventListener("click", async () => {
      button.disabled = true;
      const saved = button.dataset.watchlisted === "true";

      try {
        const result = await apiRequest(`/api/watchlist/${movie.id}`, {
          method: saved ? "DELETE" : "POST",
        });

        button.dataset.watchlisted = String(result.movie.watchlisted);
        button.textContent =
          result.movie.watchlisted ?
            "✓ Remove from watchlist"
          :  "+ Add to watchlist";

        showMessage(result.message);
      } catch (error) {
        showMessage(error.message, "error");
      } finally {
        button.disabled = false;
      }
    });
  } catch (error) {
    container.innerHTML = `
      <div class="empty-state">
        <h3>Movie unavailable</h3>
        <p>${escapeHtml(error.message)}</p>
        <a class="button button-primary" href="index.html">
          Back to discover
        </a>
      </div>`;
  }
}

async function loadWatchlist() {
  const grid = document.getElementById("watchlist-grid");

  try {
    const data = await apiRequest("/api/watchlist");

    if (data.movies.length === 0) {
      grid.innerHTML = `
        <div class="empty-state">
          <span class="empty-symbol">⌕</span>
          <h3>Your watchlist is waiting</h3>
          <p>Discover movies and save the ones you want to watch.</p>
          <a class="button button-primary" href="index.html">
            Discover movies
          </a>
        </div>`;
      return;
    }

    grid.innerHTML = data.movies.map(movieCard).join("");

    grid.querySelectorAll(".watchlist-button").forEach((button) => {
      button.addEventListener("click", async () => {
        button.disabled = true;

        try {
          await apiRequest(`/api/watchlist/${button.dataset.movieId}`, {
            method: "DELETE",
          });

          await loadWatchlist();
          showMessage("Movie removed from your watchlist.");
        } catch (error) {
          showMessage(error.message, "error");
        } finally {
          button.disabled = false;
        }
      });
    });
  } catch (error) {
    grid.innerHTML = "";
    showMessage(`Could not load watchlist: ${error.message}`, "error");
  }
}
