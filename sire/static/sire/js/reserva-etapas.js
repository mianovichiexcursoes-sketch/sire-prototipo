(() => {
  const form = document.getElementById("reserva-etapas");
  if (!form) return;
  const etapas = [...form.querySelectorAll("[data-etapa]")];
  let atual = form.querySelector(".errorlist") ? 1 : 0;
  const mostrar = () => {
    etapas.forEach((el, i) => { el.hidden = i !== atual; });
    form.querySelector("#reserva-progresso").textContent = "Etapa " + (atual + 1) + " de 3";
    if (atual === 2) {
      const p = form.querySelector("#id_ponto_embarque");
      const s = form.querySelector("input[name=assento]:checked");
      const texto = p?.selectedOptions[0]?.textContent || "";
      form.querySelector("#reserva-resumo").textContent = "Embarque: " + texto + (s ? " | Poltrona " + s.closest("label").textContent.trim() : "");
    }
  };
  form.querySelectorAll("[data-proximo], [data-voltar]").forEach(b => {
    b.hidden = false;
    b.addEventListener("click", () => {
      if (b.hasAttribute("data-proximo")) {
        const invalid = [...etapas[atual].querySelectorAll("input,select")].find(el => !el.checkValidity());
        if (invalid) { invalid.reportValidity(); return; }
        atual = Math.min(atual + 1, etapas.length - 1);
      } else atual = Math.max(atual - 1, 0);
      mostrar();
    });
  });
  form.addEventListener("submit", ev => {
    if (atual !== 2) { ev.preventDefault(); return; }
    const invalid = [...form.querySelectorAll("input,select")].find(el => !el.checkValidity());
    if (invalid) { ev.preventDefault(); atual = 1; mostrar(); invalid.reportValidity(); }
  });
  mostrar();
})();
