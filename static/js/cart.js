// animasi klik tombol tambah ke keranjang
document.addEventListener("DOMContentLoaded", function () {

    const buttons = document.querySelectorAll(".add-to-cart");

    buttons.forEach(btn => {
        btn.addEventListener("click", function (e) {
            e.preventDefault();

            // animasi feedback
            btn.innerText = "Ditambahkan ✓";
            btn.classList.remove("btn-success");
            btn.classList.add("btn-secondary");

            setTimeout(() => {
                window.location.href = btn.getAttribute("href");
            }, 600);
        });
    });

});
