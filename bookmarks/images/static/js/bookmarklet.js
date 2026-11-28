// Скрипт выполняется на странице стороннего сайта.
// document и window относятся к этой странице.
// siteUrl указывает на наш Django-сайт, куда отправляем выбранную картинку.

// Используем единый HTTPS-адрес для загрузчика, CSS и страницы создания.
// В локальной настройке mysite.com разрешается в 127.0.0.1 через /etc/hosts.
// Лучше использовать mysite.com, т.к. 127.0.0.1 не всегда работает.

// const siteUrl = '//127.0.0.1:8000/';
const siteUrl = 'https://mysite.com:8000/';
const styleUrl = siteUrl + 'static/css/bookmarklet.css'
const minWidth = 250;
const minHeight = 250;

// Загрузить CSS (Подключаем оформление виджета к странице стороннего сайта)
// Извлекается элемент head веб-сайта. Посколько head может быть только 1, то берём по индексу 0.
var head = document.getElementsByTagName('head')[0];
// Создаётся элемент link
var link = document.createElement('link');
// Устанавливаются атрибуса rel и type
link.rel = 'stylesheet';
link.type = 'text/css';
// Задаётся url таблицы стилей. Используем случайное число, чтобы никогда не загрузать стили из кеша.
link.href = styleUrl + '?r=' + Math.floor(Math.random()*9999999999999999);
// Добавить новый элемент link в элемент head
head.appendChild(link)

// Загрузить HTML
// С помощью этого кода извлекается элемент <body> и в него добавляется новая разметка HTML путём
// изменения свойства innerHTML. В тело страницы добавляется новый элемент <div>.
var body = document.getElementsByTagName('body')[0];
// <a href="#" id="close">&times;</a> тут &times; это HTML-запись символа x. Браузер отображает её как крестик.
// id="close" нужно, чтобы в будущем можно было по этому id определять элемент для привязывания функции закрытия.
boxHtml = `
    <div id="bookmarklet">
        <a href="#" id="close">&times;</a>
        <h1>Select an image to bookmark:</h1>
        <div class="images"></div>
    </div>
`;
body.innerHTML += boxHtml;

function bookmarkletLaunch() {
    bookmarklet = document.getElementById('bookmarklet');
    var imagesFound = bookmarklet.querySelector('.images');

    // При каждом запуске очищаем старые картинки и показываем окно.
    // Очистить найденные изображения
    imagesFound.innerHTML = '';
    // Показать букмарклет
    bookmarklet.style.display = 'block';

    // Событие закрытия
    bookmarklet.querySelector('#close').addEventListener('click', function(){
        bookmarklet.style.display = 'none'
    });

    // Найти изображения в DOM с расщирением jpg, jpeg или png.
    images = document.querySelectorAll('img[src$=".jpg"], img[src$=".jpeg"], img[src$=".png"]');
    // Найти изображения в DOM с минимальными размерами
    images.forEach(image => {if(image.naturalWidth >= minWidth && image.naturalHeight >= minHeight)
        // Для каждого найденного изображения создаётся новый элемент <img>, при это атрибус src,
        // Содержащий источник URL-адреса , копируется из изначального изображения и добавляется в 
        // контйенер imageFound.
        {
            var imageFound = document.createElement('img');
            imageFound.src = image.src;
            imagesFound.append(imageFound);
        }
    })

    // Событие выбора изображение
    imagesFound.querySelectorAll('img').forEach(image => {
        // К каждому элементу изображения в контейнере imagesFound прикрепляется событие click().
        image.addEventListener('click', function(event){
            // Когда пользователь кликает по любому изображению, элемент изображения, на котором было сделано
            // нажатие, сохраняется в переменной imageSelected.
            imageSelected = event.target;
            // Затем букмарклет скрывается путём установки свойства display равным none.
            bookmarklet.style.display = 'none';
            // Открывается новое окно браузера с URL-адресом страницы веб-сайта, на которой была помечена
            // закладка на новое изображение. Содержимое элемента <title> веб-сайта передаётся в URL-адрес в
            // параметре title HTTP-метода GET, а URL-адрес выбранного изображения - в параметре url.
            window.open(siteUrl + 'images/create/?url='
                        + encodeURIComponent(imageSelected.src)
                        + '&title='
                        + encodeURIComponent(document.title),
                        '_blank'); // _blank говорит открыть страницу в новой вкладке.
        })
    })
}

// Запустить букмарклет
bookmarkletLaunch();