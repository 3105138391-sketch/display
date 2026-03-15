const state = {
  games: [],
  reviews: [],
};

const mechanicLabels = {
  has_pet_system: "Pet",
  has_ugc: "UGC",
  has_trading: "Trading",
  has_ai_generation: "AI",
  has_story: "Story",
  has_multiplayer: "Multi",
  has_collection: "Collection",
  has_customization: "Customization",
};

async function loadData() {
  const [games, reviews, summary] = await Promise.all([
    fetch("./data/games.json").then((r) => r.json()),
    fetch("./data/reviews.json").then((r) => r.json()),
    fetch("./data/summary.json").then((r) => r.json()),
  ]);
  state.games = games;
  state.reviews = reviews;
  initFilters(summary);
  render();
}

function initFilters(summary) {
  fillSelect("categoryFilter", summary.categories);
  fillSelect("platformFilter", summary.platforms);
  fillSelect("gameFilter", summary.games);
  document.getElementById("categoryFilter").addEventListener("change", render);
  document.getElementById("platformFilter").addEventListener("change", render);
  document.getElementById("gameFilter").addEventListener("change", render);
  document.getElementById("keywordInput").addEventListener("input", render);
  document.getElementById("resetBtn").addEventListener("click", () => {
    document.getElementById("categoryFilter").value = "";
    document.getElementById("platformFilter").value = "";
    document.getElementById("gameFilter").value = "";
    document.getElementById("keywordInput").value = "";
    render();
  });
}

function fillSelect(id, values) {
  const select = document.getElementById(id);
  values.forEach((value) => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = value;
    select.appendChild(option);
  });
}

function currentFilters() {
  return {
    category: document.getElementById("categoryFilter").value,
    platform: document.getElementById("platformFilter").value,
    game: document.getElementById("gameFilter").value,
    keyword: document.getElementById("keywordInput").value.trim().toLowerCase(),
  };
}

function filterGames(filters) {
  return state.games.filter((game) => {
    if (filters.category && game.category !== filters.category) return false;
    if (filters.platform && game.platform !== filters.platform) return false;
    if (filters.game && game.game_name !== filters.game) return false;
    return true;
  });
}

function filterReviews(filteredGames, filters) {
  const allowedGames = new Set(filteredGames.map((g) => g.game_name));
  return state.reviews.filter((review) => {
    if (!allowedGames.has(review.game_name)) return false;
    if (filters.keyword && !String(review.review_text).toLowerCase().includes(filters.keyword)) return false;
    return true;
  });
}

function renderMetrics(filteredGames, filteredReviews) {
  const avgRatingValues = filteredGames.map((g) => Number(g.rating)).filter((v) => !Number.isNaN(v) && v > 0);
  const avgRating = avgRatingValues.length
    ? (avgRatingValues.reduce((sum, value) => sum + value, 0) / avgRatingValues.length).toFixed(2)
    : "N/A";
  const ugcCount = filteredGames.filter((g) => Number(g.has_ugc) === 1).length;

  document.getElementById("metricGames").textContent = filteredGames.length.toLocaleString();
  document.getElementById("metricReviews").textContent = filteredReviews.length.toLocaleString();
  document.getElementById("metricRating").textContent = avgRating;
  document.getElementById("metricUgc").textContent = ugcCount.toLocaleString();
}

function renderReviewCountChart(filteredGames) {
  const sorted = [...filteredGames].sort((a, b) => Number(a.review_count) - Number(b.review_count));
  Plotly.newPlot(
    "reviewCountChart",
    [
      {
        type: "bar",
        orientation: "h",
        x: sorted.map((g) => Number(g.review_count)),
        y: sorted.map((g) => g.game_name),
        marker: { color: "#b55d3d" },
      },
    ],
    baseLayout()
  );
}

function renderScatter(filteredGames) {
  Plotly.newPlot(
    "ratingSentimentChart",
    [
      {
        type: "scatter",
        mode: "markers",
        x: filteredGames.map((g) => Number(g.rating)),
        y: filteredGames.map((g) => Number(g.avg_sentiment)),
        text: filteredGames.map((g) => g.game_name),
        marker: {
          size: filteredGames.map((g) => Math.max(12, Math.sqrt(Number(g.review_count || 0)) / 3)),
          color: filteredGames.map((g) => categoryColor(g.category)),
          opacity: 0.85,
        },
      },
    ],
    {
      ...baseLayout(),
      xaxis: { title: "商店评分" },
      yaxis: { title: "平均情感分数" },
    }
  );
}

function renderMechanics(filteredGames) {
  const keys = Object.keys(mechanicLabels);
  const sorted = [...filteredGames].sort((a, b) => Number(b.review_count) - Number(a.review_count));
  Plotly.newPlot(
    "mechanicsChart",
    [
      {
        type: "heatmap",
        x: keys.map((k) => mechanicLabels[k]),
        y: sorted.map((g) => g.game_name),
        z: sorted.map((g) => keys.map((k) => Number(g[k] || 0))),
        colorscale: [
          [0, "#efe5d0"],
          [1, "#b55d3d"],
        ],
        showscale: false,
      },
    ],
    baseLayout()
  );
}

function renderMonetization(filteredGames) {
  const counts = {};
  filteredGames.forEach((g) => {
    const key = g.monetization_type || "unknown";
    counts[key] = (counts[key] || 0) + 1;
  });
  const labels = Object.keys(counts);
  Plotly.newPlot(
    "monetizationChart",
    [
      {
        type: "bar",
        x: labels,
        y: labels.map((label) => counts[label]),
        marker: { color: "#7e3f28" },
      },
    ],
    {
      ...baseLayout(),
      xaxis: { title: "商业模式" },
      yaxis: { title: "游戏数" },
    }
  );
}

function renderGamesTable(filteredGames) {
  document.getElementById("gamesCountHint").textContent = `${filteredGames.length} 条`;
  const tbody = document.querySelector("#gamesTable tbody");
  tbody.innerHTML = "";
  filteredGames
    .sort((a, b) => Number(b.review_count) - Number(a.review_count))
    .forEach((game) => {
      const tr = document.createElement("tr");
      [
        game.game_name,
        game.category,
        game.country,
        game.genre,
        game.platform,
        formatNum(game.rating, 2),
        formatInteger(game.rating_count),
        formatInteger(game.review_count),
        game.monetization_type,
        formatNum(game.ugc_ratio, 2),
      ].forEach((value) => {
        const td = document.createElement("td");
        td.textContent = value ?? "";
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
}

function renderReviewsTable(filteredReviews) {
  const tbody = document.querySelector("#reviewsTable tbody");
  tbody.innerHTML = "";
  const sliced = [...filteredReviews]
    .sort((a, b) => String(b.review_date).localeCompare(String(a.review_date)))
    .slice(0, 200);
  document.getElementById("reviewsCountHint").textContent = `展示 ${sliced.length} / ${filteredReviews.length} 条`;

  sliced.forEach((review) => {
    const tr = document.createElement("tr");
    const values = [
      review.game_name,
      review.category,
      review.platform,
      formatNum(review.rating, 1),
      formatInteger(review.likes),
      review.review_date,
      formatNum(review.sentiment_score, 2),
      review.review_text,
    ];
    values.forEach((value, index) => {
      const td = document.createElement("td");
      td.textContent = value ?? "";
      if (index === values.length - 1) td.className = "review-text";
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
}

function formatNum(value, digits) {
  const num = Number(value);
  return Number.isFinite(num) ? num.toFixed(digits) : "";
}

function formatInteger(value) {
  const num = Number(value);
  return Number.isFinite(num) ? num.toLocaleString() : "";
}

function categoryColor(category) {
  if (category === "china_culture") return "#b55d3d";
  if (category === "light_pet") return "#3c8d7f";
  if (category === "ugc_platform") return "#5870b5";
  return "#8c7d68";
}

function baseLayout() {
  return {
    paper_bgcolor: "#f7f3ea",
    plot_bgcolor: "#f7f3ea",
    margin: { l: 50, r: 20, t: 20, b: 50 },
    font: { family: "IBM Plex Sans, Noto Sans SC, sans-serif", color: "#1f1d1a" },
  };
}

function render() {
  const filters = currentFilters();
  const filteredGames = filterGames(filters);
  const filteredReviews = filterReviews(filteredGames, filters);
  renderMetrics(filteredGames, filteredReviews);
  renderReviewCountChart(filteredGames);
  renderScatter(filteredGames);
  renderMechanics(filteredGames);
  renderMonetization(filteredGames);
  renderGamesTable(filteredGames);
  renderReviewsTable(filteredReviews);
}

loadData();
