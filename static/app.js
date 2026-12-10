/* Anti-Arnaque : petites interactions côté navigateur.
   Le site fonctionne aussi SANS JavaScript : ce fichier ne fait qu'améliorer le confort. */

document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  initMenu();
  initZoneMessage();
  initExemples();
  initChargement();
  animerJauges();
});

/* ---- Thème clair / sombre, mémorisé dans le navigateur ---- */
function initTheme() {
  const racine = document.documentElement;
  const bouton = document.getElementById("theme-bouton");
  const sauve = lireStockage("theme");

  if (sauve) {
    racine.dataset.theme = sauve;
  } else if (window.matchMedia("(prefers-color-scheme: dark)").matches) {
    racine.dataset.theme = "sombre";
  } else {
    racine.dataset.theme = "clair";
  }

  bouton?.addEventListener("click", () => {
    const nouveau = racine.dataset.theme === "sombre" ? "clair" : "sombre";
    racine.dataset.theme = nouveau;
    ecrireStockage("theme", nouveau);
  });
}

/* localStorage peut être bloqué (navigation privée stricte) : on ne plante pas */
function lireStockage(cle) {
  try { return localStorage.getItem(cle); } catch { return null; }
}
function ecrireStockage(cle, valeur) {
  try { localStorage.setItem(cle, valeur); } catch { /* tant pis */ }
}

/* ---- Menu "hamburger" sur téléphone ---- */
function initMenu() {
  const bouton = document.getElementById("menu-bouton");
  const entete = document.querySelector(".entete");
  bouton?.addEventListener("click", () => {
    const ouvert = entete.classList.toggle("menu-ouvert");
    bouton.setAttribute("aria-expanded", String(ouvert));
  });
}

/* ---- Zone de message : compteur, coller, effacer ---- */
function initZoneMessage() {
  const zone = document.getElementById("message");
  if (!zone) return;
  const compteur = document.getElementById("compteur");

  const majCompteur = () => { compteur.textContent = zone.value.length; };
  zone.addEventListener("input", majCompteur);
  majCompteur();

  // Ctrl+Entrée envoie le formulaire
  zone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) zone.form.requestSubmit();
  });

  document.getElementById("bouton-coller")?.addEventListener("click", async () => {
    try {
      zone.value = await navigator.clipboard.readText();
      majCompteur();
      zone.focus();
    } catch {
      zone.focus();
      zone.placeholder = "Le navigateur bloque le collage automatique : fais Ctrl+V ici.";
    }
  });

  document.getElementById("bouton-effacer")?.addEventListener("click", () => {
    zone.value = "";
    majCompteur();
    zone.focus();
  });
}

/* ---- Boutons d'exemples : remplissent la zone de texte ---- */
function initExemples() {
  const zone = document.getElementById("message");
  document.querySelectorAll("[data-exemple]").forEach((bouton) => {
    bouton.addEventListener("click", () => {
      zone.value = bouton.dataset.exemple;
      zone.dispatchEvent(new Event("input"));
      zone.focus();
    });
  });
}

/* ---- Petite animation de chargement sur les boutons d'envoi ---- */
function initChargement() {
  document.querySelectorAll("form").forEach((form) => {
    form.addEventListener("submit", () => {
      form.querySelector(".bouton-principal")?.classList.add("en-cours");
    });
  });
}

/* ---- La jauge se remplit et le chiffre défile de 0 au score ---- */
function animerJauges() {
  document.querySelectorAll(".jauge").forEach((jauge) => {
    const score = Number(jauge.dataset.score) || 0;
    const trait = jauge.querySelector(".jauge-trait");
    const valeur = jauge.querySelector(".jauge-valeur");
    const reduit = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduit) return;

    trait.style.strokeDasharray = "0 283";
    requestAnimationFrame(() => requestAnimationFrame(() => {
      trait.style.strokeDasharray = `${(score * 2.83).toFixed(1)} 283`;
    }));

    const duree = 1100;
    const debut = performance.now();
    const etape = (maintenant) => {
      const t = Math.min((maintenant - debut) / duree, 1);
      const adouci = 1 - Math.pow(1 - t, 3);
      valeur.textContent = Math.round(score * adouci);
      if (t < 1) requestAnimationFrame(etape);
    };
    requestAnimationFrame(etape);
  });

  // On fait défiler la page jusqu'au résultat après une analyse
  document.getElementById("resultat")?.scrollIntoView({ behavior: "smooth", block: "start" });
}
