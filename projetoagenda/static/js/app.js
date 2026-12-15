// Pede confirmação antes de enviar formulários com o atributo data-confirmar (ex.: excluir).
document.querySelectorAll("form[data-confirmar]").forEach(function (form) {
    form.addEventListener("submit", function (evento) {
        if (!confirm(form.dataset.confirmar)) {
            evento.preventDefault();
        }
    });
});

// Na agenda: copia a cidade da manhã para a tarde do mesmo dia.
document.querySelectorAll(".copiar-cidade").forEach(function (botao) {
    botao.addEventListener("click", function () {
        const dia = botao.dataset.dia;
        const manha = document.getElementById("cidade_manha_" + dia);
        const tarde = document.getElementById("cidade_tarde_" + dia);
        tarde.value = manha.value;
    });
});
