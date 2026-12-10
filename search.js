"use strict";
const search = document.getElementById("filter");
if (search) {
 const days = Array.from(document.querySelectorAll(".day"));
 const status = document.getElementById("resultcount");
 const run = () => {
   const q = search.value.trim().toLocaleLowerCase();
   let count = 0;
   for (const day of days) {
     let found = 0;
     for (const card of day.querySelectorAll(".feedcard")) {
       const match = card.textContent.toLocaleLowerCase().includes(q);
       card.hidden = !match;
       if (match) { found++; count++; }
     }
     day.hidden = found === 0;
   }
   status.textContent = q ? count + " 条匹配" : "";
 };
 search.addEventListener("input",run);
}
