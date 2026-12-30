const viewer = document.getElementById("photo-viewer");
const links = [...document.querySelectorAll(".photo-grid a")];
const image = viewer.querySelector("img");
const caption = viewer.querySelector("p");
let current = 0;

function show(index) {
  current = (index + links.length) % links.length;
  const link = links[current];
  image.src = link.href;
  image.alt = link.querySelector("img").alt;
  caption.textContent = link.dataset.caption;
}

links.forEach((link, index) => {
  link.addEventListener("click", (event) => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    show(index);
    viewer.showModal();
  });
});

viewer.addEventListener("click", (event) => {
  const act = event.target.dataset.act;
  if (act === "prev") show(current - 1);
  else if (act === "next") show(current + 1);
  else if (act === "close" || event.target === viewer) viewer.close();
});

viewer.addEventListener("keydown", (event) => {
  if (event.key === "ArrowLeft") show(current - 1);
  if (event.key === "ArrowRight") show(current + 1);
});
