// ランキングデータを読み込み、種類別タブで表示する。
// 本番では data/ranking.json が楽天APIから毎朝自動生成される。
async function loadRanking() {
  const res = await fetch('data/ranking.json');
  const data = await res.json();
  const meta = document.getElementById('ranking-meta');
  meta.textContent = `出典：楽天市場ランキング（集計日：${data.collectedDate}／取得：${data.fetchedAt}）／価格は取得時点のものです`;
  if (data.dummy) document.getElementById('ranking-dummy-note').hidden = false;

  const tabs = document.getElementById('ranking-tabs');
  const list = document.getElementById('ranking-list');
  const categories = Object.keys(data.categories);

  function render(cat) {
    tabs.querySelectorAll('button').forEach(b => b.classList.toggle('active', b.dataset.cat === cat));
    list.innerHTML = '';
    data.categories[cat].forEach((item, i) => {
      const li = document.createElement('li');
      li.innerHTML = `<span class="rank-no">${i + 1}</span>
        <div>
          <div class="item-name"></div>
          <div class="item-meta">レビュー ${item.reviewCount}件／評価 ${item.reviewAverage}</div>
          <div class="item-price">${item.price.toLocaleString()}円</div>
          <a class="buy-link" href="${item.affiliateUrl}" target="_blank" rel="nofollow sponsored noopener">楽天市場で見る</a>
        </div>`;
      li.querySelector('.item-name').textContent = item.name;
      list.appendChild(li);
    });
  }

  categories.forEach((cat, idx) => {
    const b = document.createElement('button');
    b.textContent = cat;
    b.dataset.cat = cat;
    b.addEventListener('click', () => render(cat));
    tabs.appendChild(b);
    if (idx === 0) render(cat);
  });
}
loadRanking().catch(() => {
  document.getElementById('ranking-meta').textContent = 'ランキングデータの読み込みに失敗しました。';
});
