const duration = 618;
const delay = 1000;

window.animateRow = (row) => {
  const half = duration / 2;
  [...row.children].forEach((tile, i) => {
    const color = tile.dataset.color;
    delete tile.dataset.color;
    animate(tile, {
      rotateX: [0, 90],
      duration: half,
      delay: i * delay,
      ease: "inQuad",
      onComplete: () => {
        if (color) tile.dataset.color = color;
        animate(tile, { rotateX: [-90, 0], duration: half, ease: "outQuad" });
      },
    });
  });
};
