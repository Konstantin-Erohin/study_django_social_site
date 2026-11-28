/* Код вставляется внутрь href="javascript:...".
   Браузер удаляет переводы строк из адреса, поэтому комментарии //
   могут закомментировать весь остаток загрузчика. */

(function(){
    /* При первом запуске подключаем основной скрипт к текущей странице. */
    if (!window.bookmarklet) {
        bookmarklet_js = document.body.appendChild(document.createElement('script'));
        /* Случайный параметр меняет URL, чтобы загрузить свежую версию. */
        bookmarklet_js.src = 'https://mysite.com:8000/static/js/bookmarklet.js?r='+Math.floor(Math.random()*9999999999999999);
        /* Отмечаем попытку подключения скрипта.
           Эта отметка сама по себе не подтверждает успешную загрузку. */
        window.bookmarklet = true;
    }
    else {
        /* При повторном нажатии снова показываем существующий виджет. */
        bookmarkletLaunch();
    }
})();