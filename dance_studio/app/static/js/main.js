
document.addEventListener("DOMContentLoaded", function () {

    // Элементы календаря
    const calendarDays = document.getElementById("calendar-days");
    const calendarMonth = document.getElementById("calendar-month");

    const prevButton = document.getElementById("prev-month");
    const nextButton = document.getElementById("next-month");

    const selectedDateTitle = document.getElementById("selected-date");
    const emptyMessage = document.getElementById("empty-message");

    // Все карточки занятий
    const lessonCards = document.querySelectorAll(".lesson-card");

    // Даты занятий
    const lessonDates = Array.from(lessonCards).map(card => card.dataset.date);

    // Текущая дата
    const today = new Date();

    // Перевод даты в формат YYYY-MM-DD
    function formatDate(date) {

        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, "0");
        const day = String(date.getDate()).padStart(2, "0");

        return `${year}-${month}-${day}`;
    }

    // Если сегодня нет занятий, выбираем ближайшую дату из расписания
    let selectedDate = formatDate(today);

    if (!lessonDates.includes(selectedDate) && lessonDates.length > 0) {

        selectedDate = lessonDates.sort()[0];

    }

    // Дата отображаемого месяца
    let currentMonth = new Date(
        Number(selectedDate.substring(0, 4)),
        Number(selectedDate.substring(5, 7)) - 1,
        1
    );


    // Названия месяцев
    const monthNames = [
        "Январь", "Февраль", "Март",
        "Апрель", "Май", "Июнь",
        "Июль", "Август", "Сентябрь",
        "Октябрь", "Ноябрь", "Декабрь"
    ];


    // Отображение выбранной даты
    function updateSchedule() {

        const selected = new Date(
            Number(selectedDate.substring(0, 4)),
            Number(selectedDate.substring(5, 7)) - 1,
            Number(selectedDate.substring(8, 10))
        );

        selectedDateTitle.textContent = selected.toLocaleDateString(
            "ru-RU",
            {
                day: "numeric",
                month: "long",
                weekday: "long"
            }
        );

        let visibleCount = 0;

        lessonCards.forEach(card => {

            if (card.dataset.date === selectedDate) {

                card.style.display = "flex";
                visibleCount++;

            } else {

                card.style.display = "none";

            }

        });

        // Показываем сообщение, если занятий нет
        emptyMessage.style.display =
            visibleCount === 0 ? "block" : "none";

    }


    // Построение календаря
    function renderCalendar() {

        const year = currentMonth.getFullYear();
        const month = currentMonth.getMonth();

        // Заголовок календаря
        calendarMonth.textContent =
            `${monthNames[month]} ${year}`;

        // Первый день месяца
        const firstDay = new Date(year, month, 1);

        // Последний день месяца
        const lastDay = new Date(year, month + 1, 0);

        // День недели первого числа
        // Понедельник = 0, воскресенье = 6
        let startDay = firstDay.getDay() - 1;

        if (startDay < 0) {
            startDay = 6;
        }

        // Очищаем календарь
        calendarDays.innerHTML = "";


        // Пустые ячейки перед первым числом
        for (let i = 0; i < startDay; i++) {

            const emptyCell = document.createElement("div");

            calendarDays.appendChild(emptyCell);

        }


        // Создаём кнопки дней месяца
        for (let day = 1; day <= lastDay.getDate(); day++) {

            const date = new Date(year, month, day);
            const dateString = formatDate(date);

            const button = document.createElement("button");

            button.type = "button";
            button.textContent = day;

            button.classList.add("calendar__day");


            // Выбранная дата
            if (dateString === selectedDate) {

                button.classList.add("calendar__day--selected");

            }


            // Сегодняшняя дата
            if (dateString === formatDate(today)) {

                button.classList.add("calendar__day--today");

            }


            // Отметка, если в этот день есть занятия
            if (lessonDates.includes(dateString)) {

                button.classList.add("calendar__day--has-lessons");

            }


            // Выбор дня
            button.addEventListener("click", function () {

                selectedDate = dateString;

                renderCalendar();
                updateSchedule();

            });


            calendarDays.appendChild(button);

        }

    }


    // Предыдущий месяц
    prevButton.addEventListener("click", function () {

        currentMonth.setMonth(currentMonth.getMonth() - 1);

        renderCalendar();

    });


    // Следующий месяц
    nextButton.addEventListener("click", function () {

        currentMonth.setMonth(currentMonth.getMonth() + 1);

        renderCalendar();

    });


    // Первоначальная загрузка
    renderCalendar();
    updateSchedule();

});
