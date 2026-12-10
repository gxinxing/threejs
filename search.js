"use strict";
const search = document.getElementById("filter");
if (search) {
  const groups = Array.from(document.querySelectorAll(".day"), day => ({
    day,
    cards: Array.from(day.querySelectorAll(".feedcard"), card => ({
      card, text: card.textContent.toLowerCase()
    }))
  }));
  const status = document.getElementById("resultcount");
  search.addEventListener("input", () => {
    const q = search.value.trim().toLowerCase();
    let total = 0;
    for (const {day, cards} of groups) {
      let count = 0;
      for (const {card, text} of cards) {
        card.hidden = !text.includes(q);
        if (!card.hidden) count++;
      }
      day.hidden = count === 0;
      total += count;
    }
    status.textContent = q ? total + " 条匹配" : "";
  });
}
