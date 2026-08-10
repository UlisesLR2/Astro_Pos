// Archivo de seguridad y sesión
(function() {
    // 1. Verificar si está logueado
    if (sessionStorage.getItem('astroAuth') !== 'true') {
        window.location.href = 'login.html';
        return;
    }

    // 2. Temporizador de inactividad (15 minutos = 900,000 ms)
    const INACTIVITY_TIMEOUT = 15 * 60 * 1000; 
    let timeoutId;

    function logout() {
        sessionStorage.removeItem('astroAuth');
        window.location.href = 'login.html';
    }

    function resetTimer() {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => {
            alert("Tu sesión ha expirado por inactividad (15 minutos). Por seguridad, vuelve a iniciar sesión.");
            logout();
        }, INACTIVITY_TIMEOUT);
    }

    // Escuchar eventos de actividad del usuario
    window.addEventListener('mousemove', resetTimer);
    window.addEventListener('keydown', resetTimer);
    window.addEventListener('click', resetTimer);
    window.addEventListener('scroll', resetTimer);

    // Iniciar temporizador al cargar
    resetTimer();

    // Exportar función logout globalmente para los botones de "Salir"
    window.logout = logout;
})();
