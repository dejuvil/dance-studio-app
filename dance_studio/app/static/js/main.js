
document.addEventListener("DOMContentLoaded", function () {

    // Элементы календаря

    const calendarDays = document.getElementById("calendar-days");

    const calendarMonth = document.getElementById("calendar-month");

    const prevButton = document.getElementById("prev-month");

    const nextButton = document.getElementById("next-month");

    const selectedDateTitle = document.getElementById("selected-date");

    const emptyMessage = document.getElementById("empty-message");


    // Карточки занятий

    const lessonCards = Array.from(
        document.querySelectorAll(".lesson-card")
    );


    // Даты, на которые назначены занятия

    const lessonDates = new Set(
        lessonCards.map(card => card.dataset.date)
    );


    // Границы календаря

    const MIN_MONTH = new Date(2026, 10, 1);

    const MAX_MONTH = new Date(2027, 0, 1);

    const MIN_DATE = "2026-11-01";

    const MAX_DATE = "2027-01-31";


    // Сегодняшняя дата

    const today = new Date();


    // Форматирование даты YYYY-MM-DD

    function formatDate(date) {

        const year = date.getFullYear();

        const month = String(date.getMonth() + 1).padStart(2, "0");

        const day = String(date.getDate()).padStart(2, "0");

        return `${year}-${month}-${day}`;

    }


    // Названия месяцев

    const monthNames = [

        "Январь",
        "Февраль",
        "Март",
        "Апрель",
        "Май",
        "Июнь",
        "Июль",
        "Август",
        "Сентябрь",
        "Октябрь",
        "Ноябрь",
        "Декабрь"

    ];


    // Выбор первоначальной даты

    const todayString = formatDate(today);

    let selectedDate;

    if (
        todayString >= MIN_DATE &&
        todayString <= MAX_DATE &&
        lessonDates.has(todayString)
    ) {

        selectedDate = todayString;

    } else {

        selectedDate = MIN_DATE;

    }


    // Текущий отображаемый месяц

    let currentMonth = new Date(

        Number(selectedDate.substring(0, 4)),

        Number(selectedDate.substring(5, 7)) - 1,

        1

    );


    // Формирование заголовка выбранной даты

    function updateSelectedDateTitle() {

        const parts = selectedDate.split("-");

        const selected = new Date(

            Number(parts[0]),

            Number(parts[1]) - 1,

            Number(parts[2])

        );

        selectedDateTitle.textContent = selected.toLocaleDateString(

            "ru-RU",

            {

                day: "numeric",

                month: "long",

                weekday: "long"

            }

        );

    }


    // Отображение занятий выбранного дня

    function updateSchedule() {

        let visibleCount = 0;


        lessonCards.forEach(card => {

            if (card.dataset.date === selectedDate) {

                card.style.display = "flex";

                visibleCount++;

            } else {

                card.style.display = "none";

            }

        });


        // Если занятий нет

        emptyMessage.style.display =

            visibleCount === 0 ? "block" : "none";


        updateSelectedDateTitle();

    }


    // Построение календаря

    function renderCalendar() {

        const year = currentMonth.getFullYear();

        const month = currentMonth.getMonth();


        // Заголовок месяца

        calendarMonth.textContent =

            `${monthNames[month]} ${year}`;


        // Начало и конец месяца

        const firstDay = new Date(year, month, 1);

        const lastDay = new Date(year, month + 1, 0);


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


        // Создаём кнопки дней

        for (
            let day = 1;
            day <= lastDay.getDate();
            day++
        ) {

            const date = new Date(year, month, day);

            const dateString = formatDate(date);


            const button = document.createElement("button");

            button.type = "button";

            button.textContent = day;

            button.classList.add("calendar__day");


            // Выбранная дата

            if (dateString === selectedDate) {

                button.classList.add(
                    "calendar__day--selected"
                );

            }


            // Сегодняшняя дата

            if (dateString === todayString) {

                button.classList.add(
                    "calendar__day--today"
                );

            }


            // Есть занятия

            if (lessonDates.has(dateString)) {

                button.classList.add(
                    "calendar__day--has-lessons"
                );

            }


            // Выбор даты

            button.addEventListener("click", function () {

                selectedDate = dateString;

                renderCalendar();

                updateSchedule();

            });


            calendarDays.appendChild(button);

        }


        // Управление кнопками переключения месяцев

        const currentMonthDate = new Date(

            year,

            month,

            1

        );


        prevButton.disabled =

            currentMonthDate <= MIN_MONTH;


        nextButton.disabled =

            currentMonthDate >= MAX_MONTH;


        prevButton.style.opacity =

            prevButton.disabled ? "0.35" : "1";


        nextButton.style.opacity =

            nextButton.disabled ? "0.35" : "1";

    }



// Управление календарём только на страницах, где он есть

if (
    prevButton &&
    nextButton &&
    calendarDays &&
    calendarMonth &&
    selectedDateTitle &&
    emptyMessage
) {

    // Предыдущий месяц
    prevButton.addEventListener("click", function () {

        if (prevButton.disabled) {
            return;
        }

        currentMonth.setMonth(
            currentMonth.getMonth() - 1
        );

        renderCalendar();

    });

    // Следующий месяц
    nextButton.addEventListener("click", function () {

        if (nextButton.disabled) {
            return;
        }

        currentMonth.setMonth(
            currentMonth.getMonth() + 1
        );

        renderCalendar();

    });

    // Первоначальная загрузка
    renderCalendar();
    updateSchedule();

}
});



document.addEventListener("DOMContentLoaded", function () {

    const cancelForms = document.querySelectorAll(
        ".booking-card__action"
    );

    if (!cancelForms.length) {
        return;
    }

    let pendingForm = null;

    // Создаём окно подтверждения
    const dialog = document.createElement("dialog");

    dialog.className = "cancel-dialog";

    dialog.innerHTML = `
        <div class="cancel-dialog__content">

            <button
                type="button"
                class="cancel-dialog__close"
                aria-label="Закрыть"
            >
                &times;
            </button>

            <div class="cancel-dialog__icon">?</div>

            <h2>Отменить запись?</h2>

            <p>
                Вы действительно хотите отменить запись
                на это занятие?
            </p>

            <div class="cancel-dialog__actions">

                <button
                    type="button"
                    class="cancel-dialog__back"
                >
                    Вернуться
                </button>

                <button
                    type="button"
                    class="cancel-dialog__confirm"
                >
                    Да, отменить
                </button>

            </div>

        </div>
    `;

    document.body.appendChild(dialog);

    const closeButton = dialog.querySelector(
        ".cancel-dialog__close"
    );

    const backButton = dialog.querySelector(
        ".cancel-dialog__back"
    );

    const confirmButton = dialog.querySelector(
        ".cancel-dialog__confirm"
    );
    console.log("Кнопки модального окна:", {
    closeButton: closeButton,
    backButton: backButton,
    confirmButton: confirmButton
});

    // Перехватываем нажатие на отмену записи
    cancelForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            if (form.dataset.confirmed === "true") {
                return;
            }

            event.preventDefault();

            pendingForm = form;

            dialog.showModal();

        });

    });

    // Закрытие окна
    function closeDialog() {
        dialog.close();
        pendingForm = null;
    }

    closeButton.addEventListener("click", closeDialog);

    backButton.addEventListener("click", closeDialog);

    // Подтверждение отмены
    confirmButton.addEventListener("click", function () {

        if (!pendingForm) {
            return;
        }

        const form = pendingForm;

        form.dataset.confirmed = "true";

        dialog.close();

        form.submit();

    });

    // Закрытие при нажатии на затемнённый фон
    dialog.addEventListener("click", function (event) {

        if (event.target === dialog) {
            closeDialog();
        }

    });

});


