(() => {
  const form = document.getElementById("reserva-etapas");
  if (!form) return;
  const etapas = [...form.querySelectorAll("[data-etapa]")];
  let atual = form.querySelector("[data-etapa='1'] .errorlist") ? 0 : (form.querySelector(".errorlist") ? 1 : 0);
  const quem = form.querySelector("#id_quem_viaja");
  const dados = form.querySelector("#dados-viajante");
  const atualizar = () => {
    const outro = quem.value === "outro";
    dados.hidden = !outro;
    dados.querySelectorAll("input").forEach(el => {el.disabled = !outro; el.required = outro;});
  };
  quem.addEventListener("change", atualizar);
  atualizar();
  const mostrar = () => {
    etapas.forEach((el, i) => { el.hidden = i !== atual; });
    form.querySelector("#reserva-progresso").textContent = "Etapa " + (atual + 1) + " de 3";
    if (atual === 2) {
      const p = form.querySelector("#id_ponto_embarque");
      const s = form.querySelector("input[name=assento]:checked");
      const texto = p?.selectedOptions[0]?.textContent || "";
      form.querySelector("#reserva-resumo").textContent = "Viajante: " + (quem.value === "outro" ? form.querySelector("#id_viajante_nome").value : "Titular da conta") + " | Embarque: " + texto + (s ? " | Poltrona " + s.closest("label").textContent.trim() : "");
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
