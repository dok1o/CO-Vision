const DISTRICTS = [
  { id: 'alatau', lat: 43.296, lon: 76.797, names: { en: 'Alatau', ru: 'Алатауский', kk: 'Алатау' } },
  { id: 'almaly', lat: 43.253, lon: 76.928, names: { en: 'Almaly', ru: 'Алмалинский', kk: 'Алмалы' } },
  { id: 'auezov', lat: 43.238, lon: 76.833, names: { en: 'Auezov', ru: 'Ауэзовский', kk: 'Әуезов' } },
  { id: 'bostandyk', lat: 43.191, lon: 76.895, names: { en: 'Bostandyk', ru: 'Бостандыкский', kk: 'Бостандық' } },
  { id: 'zhetysu', lat: 43.301, lon: 76.934, names: { en: 'Zhetysu', ru: 'Жетысуский', kk: 'Жетісу' } },
  { id: 'medeu', lat: 43.219, lon: 76.995, names: { en: 'Medeu', ru: 'Медеуский', kk: 'Медеу' } },
  { id: 'nauryzbay', lat: 43.204, lon: 76.774, names: { en: 'Nauryzbay', ru: 'Наурызбайский', kk: 'Наурызбай' } },
  { id: 'turksib', lat: 43.319, lon: 77.009, names: { en: 'Turksib', ru: 'Турксибский', kk: 'Түрксіб' } },
];

const REPLAY_CASES = [
  { id: 'karaganda-2021', night: '2021-02-28', lat: 49.80, lon: 73.10, injured: 4, device: 'stove', names: { en: 'Karaganda', ru: 'Караганда', kk: 'Қарағанды' }, equipment: { en: 'Solid-fuel stove operation violation', ru: 'Нарушение эксплуатации твердотопливной печи', kk: 'Қатты отынды пешті пайдалану ережесінің бұзылуы' }, source: 'https://www.inform.kz/ru/chetyre-cheloveka-otravilis-ugarnym-gazom-v-karagande_a3760179' },
  { id: 'petropavl-2023', night: '2023-01-23', lat: 54.87, lon: 69.15, injured: 2, device: 'stove', names: { en: 'Petropavl', ru: 'Петропавловск', kk: 'Петропавл' }, equipment: { en: 'Early damper closure and cracks', ru: 'Раннее закрытие заслонки и трещины', kk: 'Жапқышты ерте жабу және жарықтар' }, source: 'https://www.gov.kz/memleket/entities/emer/press/news/details/493833?lang=ru' },
  { id: 'novoishimskoye-2023', night: '2023-03-07', lat: 53.203, lon: 66.826, injured: 2, device: 'stove', names: { en: 'Novoishimskoye', ru: 'Новоишимское', kk: 'Новоишимское' }, equipment: { en: 'Soot blockage and cracks', ru: 'Засор сажей и трещины', kk: 'Күйе бітелуі және жарықтар' }, source: 'https://www.gov.kz/memleket/entities/emer/press/news/details/518788?lang=ru' },
];

const COPY = {
  en: {
    prototype: 'Prototype', navOverview: 'Overview', navMethod: 'How it works', navSources: 'Data sources', liveStatus: 'Live · 30 min',
    location: 'Almaty · Early warning', pageTitle: 'Carbon monoxide weather risk', pageSubtitle: 'A 48-hour outlook for weather conditions that can weaken chimney draft in private homes.', refresh: 'Refresh data',
    cityStatus: 'City status', peakRisk: 'Peak risk', elevatedDistricts: 'Elevated districts', nextUpdate: 'Next update', checkingDistricts: 'Checking all districts', watchOrHigh: 'Watch or high level',
    mapLabel: 'District map', mapTitle: 'Risk across Almaty', low: 'Low', watch: 'Watch', high: 'High', mapLoading: 'Loading district boundaries…', mapHint: 'Select a district to view its forecast',
    selectedDistrict: 'Selected district', forecastPeak: '48-hour peak', whatHeading: 'What is happening?', whenHeading: 'When could it be dangerous?', reliabilityHeading: 'How reliable?', actionHeading: 'What should I do?',
    deviceLabel: 'Heating appliance', deviceStove: 'Stove', deviceOpen: 'Open-chamber gas', deviceClosed: 'Closed-chamber (turbo)', deviceNote: '{temp} °C flue gas · ×{factor} index',
    overviewTab: 'Public dashboard', emergencyTab: 'Emergency Dept view', emergencyLabel: 'Emergency operations', emergencyTitle: 'Tonight risk queue', emergencySubtitle: 'Districts ranked by the highest weather-risk score from 20:00 to 08:00.',
    districtColumn: 'District', scoreColumn: 'Score', levelColumn: 'Level', confidenceColumn: 'Reliability', ruleColumn: 'Alert rule', notificationServer: 'Telegram notification server', sendAlertTitle: 'Send Telegram alert', alertRuleHelp: 'Alert: YES means a red night with at least 60% red ensemble scenarios. Send alert on a row is a manual dispatcher override and always sends to Telegram.', serverAddress: 'Server address', alertToken: 'Alert token', sendAlert: 'Send alert', secretNote: 'The token stays in this browser session and is never committed to Git.', alertYes: 'Alert: YES', alertNo: 'Alert: NO', redAgreement: '{value}% red scenarios', unavailable: 'Unavailable', alertMissingConfig: 'Enter the server address and token.', alertNoEligible: 'No district meets the alert rule tonight. Manual send is still available.', alertSending: 'Sending alert…', alertFailed: 'Send failed: {message}', redHoursColumn: 'Red hours', alertSentCounts: 'Sent for {district}: {telegram} Telegram, {errors} failed.', alertBadToken: 'Wrong alert token.', alertNotConfigured: 'Alert server not configured.', alertTokenPrompt: 'Alert token (X-Alert-Token)',
    telegramTab: 'Telegram demo', telegramLabel: 'Manual Telegram status', telegramTitle: 'Send a demo status through the bot', telegramSubtitle: 'Choose a district and send one of two clearly labelled demo scenarios.', telegramAudience: 'Recipients', telegramAll: 'All subscribers', telegramAllClear: 'Send “All clear”', telegramHighRisk: 'Send “High danger”', telegramSafetyTitle: 'Demo channel', telegramSafety: 'Only users who started the bot and subscribed receive the message. Every message is labelled DEMO and browser push is not triggered.', telegramSending: 'Sending to Telegram…', telegramSent: 'Delivered to {sent} Telegram chat(s); {errors} failed.',
    expertTab: 'For experts', expertLabel: 'Meteorological detail', expertTitle: 'Forecast data for experts', expertSubtitle: 'Hourly inputs and model output for transparent review.', expertTime: 'Time', expertTemp: 'Air °C', expertT850: '850 hPa °C', expertHumidity: 'Humidity', expertWind: 'Wind m/s', expertGust: 'Gust m/s', expertCode: 'Weather code', expertRisk: 'Index', expertLevel: 'Level', expertNote: 'Source: Open-Meteo. The 850 hPa temperature is used to estimate inversion; the index is not a direct CO measurement.', expertNightPeak: 'Night peak', expertMinTemp: 'Minimum air temperature', expertMaxHumidity: 'Maximum humidity', expertMaxWind: 'Maximum gust', expertLoading: 'Loading detailed weather data…', expertFailed: 'Detailed weather data could not be loaded.',
    expertAtmosphereLabel: 'Atmosphere', expertAtmosphereTitle: 'Temperature and humidity', expertAirLegend: 'Air', expertT850Legend: '850 hPa', expertHumidityLegend: 'Humidity', expertWindLabel: 'Air flow', expertWindTitle: 'Wind and gust profile', expertWindLegend: 'Wind', expertGustLegend: 'Gust', expertWindRoseLabel: 'Almaty · 48 hours', expertWindRoseTitle: 'Wind rose', expertDirection: 'Direction', expertWindRoseNote: 'Prevailing wind: {direction} · {share}% of hours · average {speed} m/s',
    serverSecretNote: 'The alert secret stays on the server and is read from its private .env file.', alertOriginDenied: 'Open the dashboard from the notification server address to send messages.', alertMissingConfig: 'Enter the notification server address.', sendAllAlert: 'Send alert to all subscribers',
    replayTab: 'Replay', replayLabel: 'Historical case replay', replayTitle: 'Reconstruct an incident night', replayCaseLabel: 'Documented case', openSource: 'Open source ↗', selectReplay: 'Select a case to load historical weather.', replayLoading: 'Loading ERA5 historical weather…', replayFailed: 'Historical weather could not be loaded: {message}', incidentNight: 'Incident night', archiveNote: 'ERA5 archive · inversion proxy: humidity >95% and wind <2 m/s', nightPeak: 'Night peak', peakTime: 'Peak time', peoplePoisoned: '{count} people poisoned', replayBanner: 'Replay: {place}, {date} — {people}',
    backtestTab: 'Backtest', backtestLabel: 'Retrospective validation', backtestTitle: 'Incident nights vs matched controls', backtestSource: 'Frozen pilot · Nura model', backtestLoading: 'Loading backtest results…', backtestFailed: 'Backtest results could not be loaded.', poisoningNights: 'Poisoning nights', controlNights: 'Control nights', meanIndex: 'mean index', backtestSummary: 'Poisoning nights: mean index {cases} vs {controls} on control nights, n = {n}', incidentValue: 'Incident night', controlsValue: 'Control nights', importantContext: 'Important context', backtestCaveat: 'Small sample from news reports; next step — calibration on Emergency Dept data.',
    timelineLabel: '48-hour outlook', timelineTitle: 'Risk by hour', driversLabel: 'Transparent model', driversTitle: 'Why this score?',
    methodNoteTitle: 'What this forecast means', methodNote: 'CO‑Vision estimates weather-related chimney-draft risk. It does not detect carbon monoxide and does not replace a certified CO alarm, appliance maintenance, or emergency guidance.', sources: 'Sources',
    riskLow: 'Low risk', riskWatch: 'Watch', riskHigh: 'High risk', loading: 'Loading', districtSuffix: 'District',
    updated: 'Updated {time}', peakAt: '{district} peaks {time}', noElevated: 'No elevated weather-risk window is expected tonight from 20:00 to 08:00.', dangerWindow: '{level} night window: {start}–{end}. Night peak at {peak}.',
    noStrongDriver: 'No strong weather driver is present. Chimney draft should remain comparatively stable.',
    confidence: '{count} GFS scenarios: {elevated}% reach watch or high risk; {high}% reach high risk.', confidenceUnavailable: 'The ensemble feed is unavailable. No confidence percentage is claimed.',
    ensembleWarning: 'The live forecast loaded, but the 31-member ensemble feed is unavailable. Confidence percentages are hidden.', offlineWarning: 'Offline — last updated {time}', demoWarning: 'No saved forecast is available. Demonstration data is shown and must not be treated as a live forecast.',
    mapUnavailable: 'The interactive map could not load. Check the connection and refresh the page.',
    actionLow: 'Keep your certified CO alarm active and maintain normal ventilation. Continue routine chimney and appliance checks.',
    actionWatch: 'Check the chimney and CO alarm, ventilate the room, and never close the damper while fuel is still burning.',
    actionHigh: 'Ventilate before sleep, keep the damper open while fuel is burning, and test your CO alarm. If an alarm sounds or anyone feels unwell, leave immediately and call 112.',
    factors: { draft: 'Weak draft', thaw: 'Rapid thaw', inversion: 'Inversion', fog: 'Fog / humidity', gust: 'Wind gusts', frost: 'Consecutive severe frosts' },
    factorPhrases: { draft: 'warmer outdoor air is weakening chimney draft', thaw: 'a rapid thaw is reducing the temperature difference', inversion: 'warmer air above the city may trap emissions', fog: 'calm, humid or foggy air is limiting dispersion', gust: 'wind gusts may disturb chimney flow', frost: 'consecutive days below −15 °C may leave frost or ice in the flue' },
    joiner: ' and ',
  },
  ru: {
    prototype: 'Прототип', navOverview: 'Обзор', navMethod: 'Как это работает', navSources: 'Источники', liveStatus: 'Онлайн · 30 мин',
    location: 'Алматы · Раннее предупреждение', pageTitle: 'Погодный риск угарного газа', pageSubtitle: 'Прогноз на 48 часов для погодных условий, которые могут ослабить тягу дымохода в частных домах.', refresh: 'Обновить данные',
    cityStatus: 'Статус города', peakRisk: 'Пиковый риск', elevatedDistricts: 'Районы с риском', nextUpdate: 'Следующее обновление', checkingDistricts: 'Проверяем все районы', watchOrHigh: 'Жёлтый или красный уровень',
    mapLabel: 'Карта районов', mapTitle: 'Риск по Алматы', low: 'Низкий', watch: 'Внимание', high: 'Высокий', mapLoading: 'Загружаем границы районов…', mapHint: 'Выберите район, чтобы посмотреть прогноз',
    selectedDistrict: 'Выбранный район', forecastPeak: 'Пик за 48 часов', whatHeading: 'Что происходит?', whenHeading: 'Когда может быть опасно?', reliabilityHeading: 'Насколько надёжно?', actionHeading: 'Что делать?',
    deviceLabel: 'Тип отопительного прибора', deviceStove: 'Печь', deviceOpen: 'Газовая открытая камера', deviceClosed: 'Закрытая камера (турбо)', deviceNote: 'Газы {temp} °C · индекс ×{factor}',
    overviewTab: 'Общий дашборд', emergencyTab: 'Emergency Dept view', emergencyLabel: 'Оперативный режим ЧС', emergencyTitle: 'Риски на сегодняшнюю ночь', emergencySubtitle: 'Районы отсортированы по максимальному погодному риску с 20:00 до 08:00.',
    districtColumn: 'Район', scoreColumn: 'Балл', levelColumn: 'Уровень', confidenceColumn: 'Надёжность', ruleColumn: 'Правило', notificationServer: 'Сервер Telegram-уведомлений', sendAlertTitle: 'Отправить в Telegram', alertRuleHelp: 'Alert: YES — красная ночь и не менее 60% красных сценариев. Send alert в строке — ручная отправка диспетчером в Telegram.', serverAddress: 'Адрес сервера', alertToken: 'Токен оповещений', sendAlert: 'Send alert', secretNote: 'Токен хранится только в текущей сессии браузера и не попадает в Git.', alertYes: 'Alert: YES', alertNo: 'Alert: NO', redAgreement: '{value}% красных сценариев', unavailable: 'Недоступно', alertMissingConfig: 'Введите адрес сервера и токен.', alertNoEligible: 'Сегодня ни один район не проходит правило. Ручная отправка доступна.', alertSending: 'Отправляем оповещение…', alertFailed: 'Ошибка отправки: {message}', redHoursColumn: 'Красные часы', alertSentCounts: 'Отправлено ({district}): Telegram {telegram}, ошибок {errors}.', alertBadToken: 'Неверный токен оповещений.', alertNotConfigured: 'Сервер оповещений не настроен.', alertTokenPrompt: 'Токен оповещений (X-Alert-Token)',
    telegramTab: 'Демо Telegram', telegramLabel: 'Ручной статус в Telegram', telegramTitle: 'Отправить демо-статус через бота', telegramSubtitle: 'Выберите район и отправьте один из двух явно обозначенных демо-сценариев.', telegramAudience: 'Получатели', telegramAll: 'Все подписчики', telegramAllClear: 'Отправить «Всё хорошо»', telegramHighRisk: 'Отправить «Высокая опасность»', telegramSafetyTitle: 'Демо-канал', telegramSafety: 'Сообщение получат только подписчики бота. Каждое сообщение помечено как ДЕМО; browser push не запускается.', telegramSending: 'Отправляем в Telegram…', telegramSent: 'Доставлено в {sent} Telegram-чат(ов); ошибок: {errors}.',
    expertTab: 'Для экспертов', expertLabel: 'Метеорологические данные', expertTitle: 'Подробный прогноз для экспертов', expertSubtitle: 'Почасовые входные данные и результат модели для прозрачной проверки.', expertTime: 'Время', expertTemp: 'Воздух °C', expertT850: '850 гПа °C', expertHumidity: 'Влажность', expertWind: 'Ветер м/с', expertGust: 'Порывы м/с', expertCode: 'Код погоды', expertRisk: 'Индекс', expertLevel: 'Уровень', expertNote: 'Источник: Open-Meteo. Температура на 850 гПа используется для оценки инверсии; индекс не является прямым измерением CO.', expertNightPeak: 'Ночной пик', expertMinTemp: 'Минимальная температура', expertMaxHumidity: 'Максимальная влажность', expertMaxWind: 'Максимальный порыв', expertLoading: 'Загружаем подробные погодные данные…', expertFailed: 'Не удалось загрузить подробные погодные данные.',
    expertAtmosphereLabel: 'Атмосфера', expertAtmosphereTitle: 'Температура и влажность', expertAirLegend: 'Воздух', expertT850Legend: '850 гПа', expertHumidityLegend: 'Влажность', expertWindLabel: 'Воздушный поток', expertWindTitle: 'Ветер и порывы', expertWindLegend: 'Ветер', expertGustLegend: 'Порывы', expertWindRoseLabel: 'Алматы · 48 часов', expertWindRoseTitle: 'Роза ветров', expertDirection: 'Направление', expertWindRoseNote: 'Преобладающий ветер: {direction} · {share}% часов · средняя скорость {speed} м/с',
    serverSecretNote: 'Секрет хранится только на сервере и читается из закрытого файла .env.', alertOriginDenied: 'Для отправки откройте дашборд по адресу сервера уведомлений.', alertMissingConfig: 'Введите адрес сервера уведомлений.', sendAllAlert: 'Отправить всем подписчикам',
    replayTab: 'Replay', replayLabel: 'Повтор исторического случая', replayTitle: 'Восстановить ночь происшествия', replayCaseLabel: 'Подтверждённый случай', openSource: 'Открыть источник ↗', selectReplay: 'Выберите случай для загрузки архивной погоды.', replayLoading: 'Загружаем историческую погоду ERA5…', replayFailed: 'Не удалось загрузить архивную погоду: {message}', incidentNight: 'Ночь происшествия', archiveNote: 'Архив ERA5 · прокси инверсии: влажность >95% и ветер <2 м/с', nightPeak: 'Пик за ночь', peakTime: 'Время пика', peoplePoisoned: '{count} человека отравились', replayBanner: 'Replay: {place}, {date} — {people}',
    backtestTab: 'Бэктест', backtestLabel: 'Ретроспективная проверка', backtestTitle: 'Ночи отравлений и контрольные ночи', backtestSource: 'Зафиксированный пилот · модель Нуры', backtestLoading: 'Загружаем результаты бэктеста…', backtestFailed: 'Не удалось загрузить результаты бэктеста.', poisoningNights: 'Ночи отравлений', controlNights: 'Контрольные ночи', meanIndex: 'средний индекс', backtestSummary: 'Ночи отравлений: средний индекс {cases} против {controls} в контрольные ночи, n = {n}', incidentValue: 'Ночь отравления', controlsValue: 'Контрольные ночи', importantContext: 'Важное ограничение', backtestCaveat: 'Малая выборка из новостных сообщений; следующий шаг — калибровка на данных приёмных отделений.',
    timelineLabel: 'Прогноз на 48 часов', timelineTitle: 'Риск по часам', driversLabel: 'Прозрачная модель', driversTitle: 'Из чего складывается оценка?',
    methodNoteTitle: 'Что означает этот прогноз', methodNote: 'CO‑Vision оценивает погодный риск ослабления тяги. Система не измеряет угарный газ и не заменяет сертифицированный датчик CO, обслуживание оборудования и инструкции экстренных служб.', sources: 'Источники',
    riskLow: 'Низкий риск', riskWatch: 'Внимание', riskHigh: 'Высокий риск', loading: 'Загрузка', districtSuffix: 'район',
    updated: 'Обновлено в {time}', peakAt: 'Пик: {district}, {time}', noElevated: 'Сегодня ночью с 20:00 до 08:00 повышенного погодного риска не ожидается.', dangerWindow: 'Ночной период «{level}»: {start}–{end}. Ночной пик в {peak}.',
    noStrongDriver: 'Сильных погодных факторов нет. Тяга дымохода должна оставаться относительно стабильной.',
    confidence: '31 сценарий GFS: {elevated}% достигают жёлтого или красного уровня; {high}% — красного.', confidenceUnavailable: 'Ансамблевый прогноз недоступен. Процент уверенности не рассчитывается.',
    ensembleWarning: 'Основной прогноз загружен, но ансамбль из 31 сценария недоступен. Проценты уверенности скрыты.', offlineWarning: 'Офлайн — последние данные на {time}', demoWarning: 'Сохранённого прогноза нет. Показаны демонстрационные данные — их нельзя считать реальным прогнозом.',
    mapUnavailable: 'Интерактивная карта не загрузилась. Проверьте подключение и обновите страницу.',
    actionLow: 'Держите сертифицированный датчик CO включённым и поддерживайте обычную вентиляцию. Регулярно проверяйте дымоход и оборудование.',
    actionWatch: 'Проверьте дымоход и датчик CO, проветрите помещение и не закрывайте заслонку, пока топливо продолжает гореть.',
    actionHigh: 'Проветрите помещение перед сном, не закрывайте заслонку во время горения и проверьте датчик CO. При тревоге или плохом самочувствии немедленно выйдите и позвоните 112.',
    factors: { draft: 'Ослабление тяги', thaw: 'Резкая оттепель', inversion: 'Инверсия', fog: 'Туман / влажность', gust: 'Порывы ветра', frost: 'Серия сильных морозов' },
    factorPhrases: { draft: 'потепление ослабляет тягу дымохода', thaw: 'резкая оттепель уменьшает разницу температур', inversion: 'тёплый слой над городом может удерживать выбросы', fog: 'штиль, высокая влажность или туман мешают рассеиванию', gust: 'порывы ветра могут нарушить тягу', frost: 'несколько дней ниже −15 °C могли привести к обмерзанию дымохода' },
    joiner: ' и ',
  },
  kk: {
    prototype: 'Прототип', navOverview: 'Шолу', navMethod: 'Қалай жұмыс істейді', navSources: 'Дереккөздер', liveStatus: 'Нақты уақыт · 30 мин',
    location: 'Алматы · Ерте ескерту', pageTitle: 'Иіс газының ауа райына байланысты қаупі', pageSubtitle: 'Жеке үйлердегі мұржа тартуын әлсіретуі мүмкін ауа райының 48 сағаттық болжамы.', refresh: 'Деректерді жаңарту',
    cityStatus: 'Қала жағдайы', peakRisk: 'Ең жоғары қауіп', elevatedDistricts: 'Қауіпті аудандар', nextUpdate: 'Келесі жаңарту', checkingDistricts: 'Барлық аудандар тексерілуде', watchOrHigh: 'Сары немесе қызыл деңгей',
    mapLabel: 'Аудандар картасы', mapTitle: 'Алматыдағы қауіп', low: 'Төмен', watch: 'Назар аудару', high: 'Жоғары', mapLoading: 'Аудан шекаралары жүктелуде…', mapHint: 'Болжамды көру үшін ауданды таңдаңыз',
    selectedDistrict: 'Таңдалған аудан', forecastPeak: '48 сағаттағы шың', whatHeading: 'Не болып жатыр?', whenHeading: 'Қай кезде қауіпті болуы мүмкін?', reliabilityHeading: 'Қаншалықты сенімді?', actionHeading: 'Не істеу керек?',
    deviceLabel: 'Жылыту құрылғысы', deviceStove: 'Пеш', deviceOpen: 'Ашық камералы газ', deviceClosed: 'Жабық камера (турбо)', deviceNote: 'Газ температурасы {temp} °C · индекс ×{factor}',
    overviewTab: 'Жалпы дашборд', emergencyTab: 'Emergency Dept view', emergencyLabel: 'Төтенше жағдай режимі', emergencyTitle: 'Бүгінгі түнгі қауіп кезегі', emergencySubtitle: 'Аудандар 20:00–08:00 аралығындағы ең жоғары ауа райы қаупі бойынша реттелген.',
    districtColumn: 'Аудан', scoreColumn: 'Балл', levelColumn: 'Деңгей', confidenceColumn: 'Сенімділік', ruleColumn: 'Ереже', notificationServer: 'Telegram хабарлама сервері', sendAlertTitle: 'Telegram-ға жіберу', alertRuleHelp: 'Alert: YES — қызыл түн және кемінде 60% қызыл сценарий. Жолдағы Send alert — диспетчердің Telegram-ға қолмен жіберуі.', serverAddress: 'Сервер мекенжайы', alertToken: 'Ескерту токені', sendAlert: 'Send alert', secretNote: 'Токен тек осы браузер сессиясында сақталады және Git-ке түспейді.', alertYes: 'Alert: YES', alertNo: 'Alert: NO', redAgreement: '{value}% қызыл сценарий', unavailable: 'Қолжетімсіз', alertMissingConfig: 'Сервер мекенжайы мен токенді енгізіңіз.', alertNoEligible: 'Бүгін бірде-бір аудан ережеге сай емес. Қолмен жіберу қолжетімді.', alertSending: 'Ескерту жіберілуде…', alertFailed: 'Жіберу қатесі: {message}', redHoursColumn: 'Қызыл сағаттар', alertSentCounts: 'Жіберілді ({district}): Telegram {telegram}, қате {errors}.', alertBadToken: 'Ескерту токені қате.', alertNotConfigured: 'Ескерту сервері бапталмаған.', alertTokenPrompt: 'Ескерту токені (X-Alert-Token)',
    telegramTab: 'Telegram демосы', telegramLabel: 'Telegram-дағы қолмен статус', telegramTitle: 'Бот арқылы демо-статус жіберу', telegramSubtitle: 'Ауданды таңдап, екі демо-сценарийдің бірін жіберіңіз.', telegramAudience: 'Алушылар', telegramAll: 'Барлық жазылушылар', telegramAllClear: '«Бәрі жақсы» жіберу', telegramHighRisk: '«Жоғары қауіп» жіберу', telegramSafetyTitle: 'Демо арна', telegramSafety: 'Хабарламаны тек бот жазылушылары алады. Әр хабарлама ДЕМО деп белгіленеді; browser push іске қосылмайды.', telegramSending: 'Telegram-ға жіберілуде…', telegramSent: '{sent} Telegram чатқа жеткізілді; қате: {errors}.',
    expertTab: 'Сарапшыларға', expertLabel: 'Метеорологиялық деректер', expertTitle: 'Сарапшыларға арналған толық болжам', expertSubtitle: 'Ашық тексеруге арналған сағаттық кіріс деректері мен модель нәтижесі.', expertTime: 'Уақыт', expertTemp: 'Ауа °C', expertT850: '850 гПа °C', expertHumidity: 'Ылғалдылық', expertWind: 'Жел м/с', expertGust: 'Екпін м/с', expertCode: 'Ауа райы коды', expertRisk: 'Индекс', expertLevel: 'Деңгей', expertNote: 'Дереккөз: Open-Meteo. 850 гПа температурасы инверсияны бағалау үшін қолданылады; индекс CO-ны тікелей өлшемейді.', expertNightPeak: 'Түнгі шың', expertMinTemp: 'Ең төмен температура', expertMaxHumidity: 'Ең жоғары ылғалдылық', expertMaxWind: 'Ең жоғары екпін', expertLoading: 'Толық ауа райы деректері жүктелуде…', expertFailed: 'Толық ауа райы деректерін жүктеу мүмкін болмады.',
    expertAtmosphereLabel: 'Атмосфера', expertAtmosphereTitle: 'Температура және ылғалдылық', expertAirLegend: 'Ауа', expertT850Legend: '850 гПа', expertHumidityLegend: 'Ылғалдылық', expertWindLabel: 'Ауа ағыны', expertWindTitle: 'Жел және екпін', expertWindLegend: 'Жел', expertGustLegend: 'Екпін', expertWindRoseLabel: 'Алматы · 48 сағат', expertWindRoseTitle: 'Жел раушаны', expertDirection: 'Бағыт', expertWindRoseNote: 'Басым жел: {direction} · сағаттардың {share}% · орташа жылдамдық {speed} м/с',
    serverSecretNote: 'Құпия тек серверде сақталып, жабық .env файлынан оқылады.', alertOriginDenied: 'Жіберу үшін дашбордты хабарлама серверінің мекенжайынан ашыңыз.', alertMissingConfig: 'Хабарлама серверінің мекенжайын енгізіңіз.', sendAllAlert: 'Барлық жазылушыларға жіберу',
    replayTab: 'Replay', replayLabel: 'Тарихи жағдайды қайталау', replayTitle: 'Оқиға түнін қалпына келтіру', replayCaseLabel: 'Расталған жағдай', openSource: 'Дереккөзді ашу ↗', selectReplay: 'Архивтік ауа райын жүктеу үшін жағдайды таңдаңыз.', replayLoading: 'ERA5 тарихи ауа райы жүктелуде…', replayFailed: 'Архивтік ауа райын жүктеу мүмкін болмады: {message}', incidentNight: 'Оқиға түні', archiveNote: 'ERA5 архиві · инверсия проксиі: ылғал >95% және жел <2 м/с', nightPeak: 'Түнгі шың', peakTime: 'Шың уақыты', peoplePoisoned: '{count} адам зардап шекті', replayBanner: 'Replay: {place}, {date} — {people}',
    backtestTab: 'Бэктест', backtestLabel: 'Ретроспективті тексеру', backtestTitle: 'Улану түндері және бақылау түндері', backtestSource: 'Бекітілген пилот · Нұра моделі', backtestLoading: 'Бэктест нәтижелері жүктелуде…', backtestFailed: 'Бэктест нәтижелерін жүктеу мүмкін болмады.', poisoningNights: 'Улану түндері', controlNights: 'Бақылау түндері', meanIndex: 'орташа индекс', backtestSummary: 'Улану түндері: орташа индекс {cases}, бақылау түндерінде {controls}, n = {n}', incidentValue: 'Улану түні', controlsValue: 'Бақылау түндері', importantContext: 'Маңызды шектеу', backtestCaveat: 'Жаңалықтардан алынған шағын іріктеме; келесі қадам — қабылдау бөлімдерінің деректерімен калибрлеу.',
    timelineLabel: '48 сағаттық болжам', timelineTitle: 'Сағаттық қауіп', driversLabel: 'Түсінікті модель', driversTitle: 'Баға неден құралады?',
    methodNoteTitle: 'Бұл болжам нені білдіреді', methodNote: 'CO‑Vision мұржа тартуының ауа райына байланысты әлсіреу қаупін бағалайды. Жүйе иіс газын өлшемейді және сертификатталған CO датчигін, жабдықты тексеруді немесе төтенше қызмет нұсқаулығын алмастырмайды.', sources: 'Дереккөздер',
    riskLow: 'Төмен қауіп', riskWatch: 'Назар аудару', riskHigh: 'Жоғары қауіп', loading: 'Жүктелуде', districtSuffix: 'ауданы',
    updated: '{time} жаңартылды', peakAt: 'Шың: {district}, {time}', noElevated: 'Бүгін түнде 20:00–08:00 аралығында жоғары ауа райы қаупі күтілмейді.', dangerWindow: '«{level}» түнгі кезеңі: {start}–{end}. Түнгі шың: {peak}.',
    noStrongDriver: 'Күшті ауа райы факторы жоқ. Мұржа тартуы салыстырмалы түрде тұрақты болуы тиіс.',
    confidence: 'GFS-тің 31 сценарийі: {elevated}% сары немесе қызыл деңгейге, {high}% қызыл деңгейге жетеді.', confidenceUnavailable: 'Ансамбль болжамы қолжетімсіз. Сенімділік пайызы есептелмейді.',
    ensembleWarning: 'Негізгі болжам жүктелді, бірақ 31 сценарийлік ансамбль қолжетімсіз. Сенімділік пайызы жасырылды.', offlineWarning: 'Офлайн — соңғы деректер {time}', demoWarning: 'Сақталған болжам жоқ. Демонстрациялық деректер көрсетілді — оларды нақты болжам деп қабылдамаңыз.',
    mapUnavailable: 'Интерактивті карта жүктелмеді. Байланысты тексеріп, бетті жаңартыңыз.',
    actionLow: 'Сертификатталған CO датчигін қосулы ұстаңыз және қалыпты желдетуді сақтаңыз. Мұржа мен жабдықты тұрақты тексеріңіз.',
    actionWatch: 'Мұржа мен CO датчигін тексеріңіз, бөлмені желдетіңіз және отын жанып жатқанда жапқышты жаппаңыз.',
    actionHigh: 'Ұйқы алдында бөлмені желдетіңіз, жану кезінде жапқышты жаппаңыз және CO датчигін тексеріңіз. Дабыл берілсе немесе біреу өзін жайсыз сезінсе, дереу шығып, 112-ге қоңырау шалыңыз.',
    factors: { draft: 'Тартудың әлсіреуі', thaw: 'Күрт жылыну', inversion: 'Инверсия', fog: 'Тұман / ылғал', gust: 'Жел екпіні', frost: 'Қатты аяздар қатары' },
    factorPhrases: { draft: 'күннің жылынуы мұржа тартуын әлсіретеді', thaw: 'күрт жылыну температура айырмасын азайтады', inversion: 'қала үстіндегі жылы қабат шығарындыларды ұстап қалуы мүмкін', fog: 'тынық, ылғалды немесе тұманды ауа таралуды шектейді', gust: 'жел екпіні мұржа тартуын бұзуы мүмкін', frost: '−15 °C-тан төмен бірнеше күн мұржаның мұздануына әкелуі мүмкін' },
    joiner: ' және ',
  },
};

const COLORS = { low: '#17824f', medium: '#d89b00', high: '#c9413a', empty: '#9aa49d' };
const FORECAST_FIELDS = ['temperature_2m', 'temperature_850hPa', 'relative_humidity_2m', 'wind_speed_10m', 'wind_direction_10m', 'wind_gusts_10m', 'weather_code'];
const RISK_WEIGHTS = { draft: .30, thaw: .20, inversion: .20, fog: .10, gust: .10, frost: .10 };
const DEVICES = {
  stove: { flueTemperature: 200, multiplier: 1.0 },
  open_chamber: { flueTemperature: 120, multiplier: 1.0 },
  closed_chamber: { flueTemperature: 120, multiplier: 0.4 },
};
const ENSEMBLE_MODEL = 'gfs_seamless';
const FORECAST_CACHE_KEY = 'co-vision-live-forecast-v1';
const ENSEMBLE_MEMBER_SUFFIXES = ['', ...Array.from({ length: 30 }, (_, index) => `_member${String(index + 1).padStart(2, '0')}`)];
const REFRESH_INTERVAL_MS = 30 * 60 * 1000;
const browserLocation = typeof location === 'undefined' ? { search: '' } : location;
const browserStorage = typeof localStorage === 'undefined' ? { getItem: () => null, setItem: () => {} } : localStorage;
const browserSession = typeof sessionStorage === 'undefined' ? { getItem: () => null, setItem: () => {} } : sessionStorage;
const query = new URLSearchParams(browserLocation.search), requestedLanguage = query.get('lang'), requestedView = query.get('view');
const state = {
  forecasts: new Map(), selected: 'bostandyk', device: 'open_chamber', activeView: ['emergency', 'replay', 'backtest', 'telegram', 'expert'].includes(requestedView) ? requestedView : 'overview', language: COPY[requestedLanguage] ? requestedLanguage : (browserStorage.getItem('co-vision-language') || 'en'), demo: false,
  deterministicRows: [], ensembleRows: [], cachedEnsembles: {},
  replaySelected: 'karaganda-2021', replayResult: null, replayLoading: false, replayError: null,
  backtestData: null, backtestLoading: false, backtestError: null,
  alertSending: false, alertStatusKey: null, alertStatusVars: {}, alertStatusClass: '',
  telegramSending: false,
  expertRows: null, expertLoading: false, expertError: null,
  loading: false, lastUpdated: null, nextRefreshAt: null, refreshTimer: null, countdownTimer: null,
  map: null, geoLayer: null, districtLayers: new Map(), bannerKey: null, bannerVars: {},
};
const $ = (id) => document.getElementById(id);

function tr(key, vars = {}) {
  const value = COPY[state.language][key] ?? COPY.en[key] ?? key;
  if (typeof value !== 'string') return value;
  return value.replace(/\{(\w+)\}/g, (_, name) => vars[name] ?? `{${name}}`);
}
function districtName(district) { return district.names[state.language] || district.names.en; }
function locale() { return state.language === 'ru' ? 'ru-RU' : state.language === 'kk' ? 'kk-KZ' : 'en-GB'; }
function clamp(value, min = 0, max = 1) { return Math.max(min, Math.min(max, value)); }
function level(score) { return score >= 60 ? 'high' : score >= 35 ? 'medium' : 'low'; }
function levelLabel(score) { return tr(score >= 60 ? 'riskHigh' : score >= 35 ? 'riskWatch' : 'riskLow'); }
function formatHour(iso) { return new Intl.DateTimeFormat(locale(), { weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date(iso)); }
function formatShortHour(iso) { return new Intl.DateTimeFormat(locale(), { hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date(iso)); }
function formatClock(date) { return new Intl.DateTimeFormat(locale(), { hour: '2-digit', minute: '2-digit', hour12: false }).format(date); }
function almatyDateString(date = new Date()) {
  const parts = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Almaty', year: 'numeric', month: '2-digit', day: '2-digit' }).formatToParts(date);
  const value = Object.fromEntries(parts.map((part) => [part.type, part.value]));
  return `${value.year}-${value.month}-${value.day}`;
}

function draftPressure(tempC, flueC = 120, height = 5, pressure = 92000) {
  return 0.0342 * pressure * height * (1 / (tempC + 273.15) - 1 / (flueC + 273.15));
}
function scoreHour(row, temp24hAgo, frostDays = 0, device = 'open_chamber', archiveProxy = false) {
  const deviceConfig = DEVICES[device];
  if (!deviceConfig) throw new Error(`Unknown device: ${device}`);
  const temp = Number(row.temperature_2m), t850 = Number(row.temperature_850hPa), rh = Number(row.relative_humidity_2m);
  const wind = Number(row.wind_speed_10m), gust = Number(row.wind_gusts_10m), code = Number(row.weather_code);
  const calmHumid = rh > 95 && wind < 2;
  const factors = {
    draft: clamp(1 - draftPressure(temp, deviceConfig.flueTemperature) / draftPressure(-10, deviceConfig.flueTemperature)),
    thaw: clamp((temp - temp24hAgo) / 8),
    inversion: archiveProxy ? Number(calmHumid) : Number.isFinite(t850) ? clamp((t850 - temp) / 5) : 0,
    fog: (code === 45 || code === 48 || calmHumid) ? 1 : 0,
    gust: clamp((gust - 10) / 10),
    frost: clamp(frostDays / 3),
  };
  const score = 100 * deviceConfig.multiplier * Object.keys(RISK_WEIGHTS).reduce((sum, key) => sum + RISK_WEIGHTS[key] * factors[key], 0);
  return { score: Math.round(score * 1e10) / 1e10, factors };
}
function shiftDate(dateString, days) {
  const date = new Date(`${dateString}T00:00:00Z`); date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}
function frostRunForDate(rows, dateString) {
  const temperaturesByDate = new Map();
  rows.forEach((row) => {
    const day = String(row.time).slice(0, 10), temp = Number(row.temperature_2m);
    if (!Number.isFinite(temp)) return;
    if (!temperaturesByDate.has(day)) temperaturesByDate.set(day, []);
    temperaturesByDate.get(day).push(temp);
  });
  let count = 0;
  for (let offset = 1; offset <= 3; offset += 1) {
    const temperatures = temperaturesByDate.get(shiftDate(dateString, -offset));
    if (!temperatures || temperatures.length < 24 || Math.min(...temperatures) >= -15) break;
    count += 1;
  }
  return count;
}
function rowsFromHourly(hourly, memberSuffix = '') {
  return hourly.time.map((time, index) => Object.fromEntries([['time', time], ...FORECAST_FIELDS.map((key) => [key, hourly[`${key}${memberSuffix}`]?.[index] ?? null])]));
}
function analyseForecast(district, rows, device = state.device) {
  const now = Date.now();
  const match = rows.findIndex((row) => new Date(row.time).getTime() >= now - 60 * 60 * 1000);
  const futureStart = match < 0 ? Math.min(24, rows.length - 1) : match;
  const scoreAt = (row, index) => {
    const ago = rows[Math.max(0, index - 24)]?.temperature_2m ?? row.temperature_2m;
    const frostDays = frostRunForDate(rows, String(row.time).slice(0, 10));
    return { ...row, ...scoreHour(row, ago, frostDays, device) };
  };
  const future = rows.slice(futureStart, futureStart + 48).map((row, idx) => scoreAt(row, futureStart + idx));
  if (!future.length) throw new Error('No future forecast hours returned');
  const peak = future.reduce((best, row) => row.score > best.score ? row : best, future[0]);
  const night = almatyDateString(), nightStart = `${night}T20:00`, nightEnd = `${shiftDate(night, 1)}T08:00`;
  const nightHours = rows.map((row, index) => ({ row, index })).filter(({ row }) => row.time >= nightStart && row.time <= nightEnd).map(({ row, index }) => scoreAt(row, index));
  const nightPeak = nightHours.length ? nightHours.reduce((best, row) => row.score > best.score ? row : best, nightHours[0]) : peak;
  return { district, hours: future, peak, nightHours, nightPeak, highHours: future.filter((row) => row.score >= 60), watchHours: future.filter((row) => row.score >= 35) };
}
function summarizeEnsemble(memberResults, model = 'GFS 31') {
  const counts = memberResults.reduce((total, result) => { total[level(result.peak.score)] += 1; return total; }, { low: 0, medium: 0, high: 0 });
  const memberCount = memberResults.length;
  const percentages = Object.fromEntries(Object.entries(counts).map(([key, count]) => [key, count / memberCount * 100]));
  return { model, memberCount, counts, percentages, elevatedPercent: percentages.medium + percentages.high, highPercent: percentages.high };
}
function analyseEnsemble(district, memberRows, device = state.device) {
  const memberResults = memberRows.map((rows) => analyseForecast(district, rows, device));
  const summary = summarizeEnsemble(memberResults), nightRed = memberResults.filter((result) => result.nightPeak.score >= 60).length;
  return { ...summary, nightRed, nightRedPercent: nightRed / memberResults.length * 100 };
}

function demoRows(districtIndex, memberIndex = 0) {
  const rows = [], start = new Date(); start.setMinutes(0, 0, 0); start.setHours(start.getHours() - 96);
  for (let i = 0; i < 144; i++) {
    const date = new Date(start.getTime() + i * 3600000), localHour = date.getHours();
    const night = Math.cos((localHour - 4) / 24 * Math.PI * 2), wave = Math.sin((i + districtIndex * 2) / 8);
    const perturbation = memberIndex ? Math.sin((i + memberIndex * 1.7) / 6) * 1.2 + (memberIndex - 25) * .035 : 0;
    const temp = -3 + 5 * night + i * .075 + districtIndex * .12 + perturbation;
    rows.push({ time: date.toISOString(), temperature_2m: temp, temperature_850hPa: temp + 1.6 + Math.max(0, wave * 2.2), relative_humidity_2m: clamp(76 + Math.max(0, night) * 19 + perturbation * 2, 35, 100), wind_speed_10m: Math.max(.2, 1.2 + Math.abs(wave) * 3 + perturbation * .2), wind_gusts_10m: Math.max(1, 7 + Math.abs(wave) * 9 + perturbation), weather_code: localHour > 1 && localHour < 7 && (districtIndex + memberIndex) % 3 === 0 ? 45 : 3 });
  }
  return rows;
}

function multiLocationParams(extra = {}) {
  return new URLSearchParams({ latitude: DISTRICTS.map((d) => d.lat).join(','), longitude: DISTRICTS.map((d) => d.lon).join(','), hourly: FORECAST_FIELDS.join(','), wind_speed_unit: 'ms', timezone: 'Asia/Almaty', past_days: '4', forecast_days: '3', ...extra });
}
async function fetchJson(url, label) { const response = await fetch(url); if (!response.ok) throw new Error(`${label} returned ${response.status}`); return response.json(); }
async function fetchDeterministicForecasts() {
  const data = await fetchJson(`https://api.open-meteo.com/v1/forecast?${multiLocationParams()}`, 'Weather API');
  const locations = Array.isArray(data) ? data : [data];
  if (locations.length !== DISTRICTS.length) throw new Error('Unexpected location count');
  return locations.map((location) => rowsFromHourly(location.hourly));
}
async function fetchEnsembleForecasts() {
  const data = await fetchJson(`https://ensemble-api.open-meteo.com/v1/ensemble?${multiLocationParams({ models: ENSEMBLE_MODEL })}`, 'Ensemble API');
  const locations = Array.isArray(data) ? data : [data];
  if (locations.length !== DISTRICTS.length) throw new Error('Unexpected ensemble location count');
  return locations.map((location) => ENSEMBLE_MEMBER_SUFFIXES.map((suffix) => rowsFromHourly(location.hourly, suffix)));
}

function buildCachedEnsembles() {
  if (state.ensembleRows.length !== DISTRICTS.length) return {};
  return Object.fromEntries(Object.keys(DEVICES).map((device) => [device, DISTRICTS.map((district, index) => analyseEnsemble(district, state.ensembleRows[index], device))]));
}
function saveForecastCache(savedAt) {
  const payload = { version: 1, savedAt: savedAt.toISOString(), deterministicRows: state.deterministicRows, ensembleSummaries: state.cachedEnsembles };
  try { browserStorage.setItem(FORECAST_CACHE_KEY, JSON.stringify(payload)); }
  catch (error) { console.warn('Forecast cache could not be saved', error); }
}
function loadForecastCache() {
  try {
    const raw = browserStorage.getItem(FORECAST_CACHE_KEY); if (!raw) return null;
    const cache = JSON.parse(raw), savedAt = new Date(cache.savedAt);
    if (cache.version !== 1 || !Number.isFinite(savedAt.getTime()) || !Array.isArray(cache.deterministicRows) || cache.deterministicRows.length !== DISTRICTS.length) return null;
    return { savedAt, deterministicRows: cache.deterministicRows, ensembleSummaries: cache.ensembleSummaries || {} };
  } catch (error) { console.warn('Forecast cache could not be read', error); return null; }
}

function rebuildForecasts() {
  state.forecasts.clear();
  DISTRICTS.forEach((district, index) => {
    const result = analyseForecast(district, state.deterministicRows[index], state.device);
    if (state.ensembleRows[index]) result.ensemble = analyseEnsemble(district, state.ensembleRows[index], state.device);
    else if (state.cachedEnsembles[state.device]?.[index]) result.ensemble = state.cachedEnsembles[state.device][index];
    state.forecasts.set(district.id, result);
  });
}

function applyTranslations() {
  document.documentElement.lang = state.language;
  document.querySelectorAll('[data-i18n]').forEach((node) => { node.textContent = tr(node.dataset.i18n); });
  document.querySelectorAll('[data-lang]').forEach((button) => button.classList.toggle('active', button.dataset.lang === state.language));
  document.title = `CO‑Vision · ${tr('mapTitle')}`;
  populateDistrictSelect();
  populateTelegramDistrict(); populateExpertDistrict();
  renderDevicePicker();
  renderAll();
  setView(state.activeView);
  renderBanner();
}
function setLanguage(language) {
  if (!COPY[language]) return;
  state.language = language; browserStorage.setItem('co-vision-language', language); applyTranslations();
}
function renderDevicePicker() {
  const config = DEVICES[state.device];
  document.querySelectorAll('[data-device]').forEach((button) => {
    const active = button.dataset.device === state.device;
    button.classList.toggle('active', active); button.setAttribute('aria-pressed', String(active));
  });
  $('device-note').textContent = tr('deviceNote', { temp: config.flueTemperature, factor: config.multiplier.toFixed(1) });
}
function setDevice(device) {
  if (!DEVICES[device] || device === state.device) return;
  state.device = device; renderDevicePicker();
  browserStorage.setItem('co-vision-device', device); loadForecasts();
}
function deviceLabel(device = state.device) {
  return tr(device === 'stove' ? 'deviceStove' : device === 'closed_chamber' ? 'deviceClosed' : 'deviceOpen');
}
function replayCaseName(item) { return item.names[state.language] || item.names.en; }
function formatReplayDate(dateString) { return new Intl.DateTimeFormat(locale(), { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).format(new Date(`${dateString}T12:00:00Z`)); }
function setView(view) {
  if (!['overview', 'emergency', 'replay', 'backtest', 'telegram', 'expert'].includes(view)) return;
  state.activeView = view;
  document.querySelectorAll('[data-view]').forEach((button) => {
    const active = button.dataset.view === view; button.classList.toggle('active', active); button.setAttribute('aria-selected', String(active));
  });
  $('overview-view').hidden = view !== 'overview'; $('emergency-view').hidden = view !== 'emergency'; $('replay-view').hidden = view !== 'replay'; $('backtest-view').hidden = view !== 'backtest'; $('telegram-view').hidden = view !== 'telegram'; $('expert-view').hidden = view !== 'expert';
  if (view === 'emergency') renderEmergency();
  if (view === 'replay') { renderReplay(); if (!state.replayResult && !state.replayLoading) loadReplay(state.replaySelected); }
  if (view === 'backtest') { renderBacktest(); if (!state.backtestData && !state.backtestLoading) loadBacktest(); }
  if (view === 'expert') { renderExpert(); if (!state.expertRows && !state.expertLoading) loadExpertWeather(); }
}
function populateReplaySelect() {
  const select = $('replay-select');
  select.innerHTML = REPLAY_CASES.map((item) => `<option value="${item.id}">${replayCaseName(item)} · ${formatReplayDate(item.night)}</option>`).join('');
  select.value = state.replaySelected;
}
function archiveParams(item) {
  return new URLSearchParams({ latitude: item.lat, longitude: item.lon, start_date: shiftDate(item.night, -4), end_date: shiftDate(item.night, 1), hourly: ['temperature_2m', 'relative_humidity_2m', 'wind_speed_10m', 'wind_gusts_10m', 'weather_code'].join(','), models: 'era5', timezone: 'Asia/Almaty', wind_speed_unit: 'ms' });
}
function replayCacheKey(id) { return `co-vision-replay-${id}-v1`; }
function loadReplayCache(id) {
  try { const cached = JSON.parse(browserStorage.getItem(replayCacheKey(id))); return Array.isArray(cached?.rows) ? cached.rows : null; }
  catch (error) { console.warn('Replay cache could not be read', error); return null; }
}
function saveReplayCache(id, rows) {
  try { browserStorage.setItem(replayCacheKey(id), JSON.stringify({ savedAt: new Date().toISOString(), rows })); }
  catch (error) { console.warn('Replay cache could not be saved', error); }
}
function analyseReplay(item, rows) {
  const start = `${item.night}T20:00`, end = `${shiftDate(item.night, 1)}T08:00`;
  const hours = rows.map((row, index) => ({ row, index })).filter(({ row }) => row.time >= start && row.time <= end).map(({ row, index }) => {
    const previous = rows[Math.max(0, index - 24)]?.temperature_2m ?? row.temperature_2m, frostDays = frostRunForDate(rows, row.time.slice(0, 10));
    return { ...row, ...scoreHour(row, previous, frostDays, item.device, true) };
  });
  if (!hours.length) throw new Error('No archive hours returned for the incident night');
  return { item, hours, peak: hours.reduce((best, row) => row.score > best.score ? row : best, hours[0]) };
}
async function loadReplay(id) {
  const item = REPLAY_CASES.find((entry) => entry.id === id); if (!item || state.replayLoading) return;
  state.replaySelected = id; state.replayLoading = true; state.replayError = null; state.replayResult = null; renderReplay();
  try {
    let rows;
    try {
      const data = await fetchJson(`https://archive-api.open-meteo.com/v1/archive?${archiveParams(item)}`, 'Archive API'); rows = rowsFromHourly(data.hourly); saveReplayCache(id, rows);
    } catch (error) { rows = loadReplayCache(id); if (!rows) throw error; }
    state.replayResult = analyseReplay(item, rows);
  } catch (error) { state.replayError = error.message; }
  finally { state.replayLoading = false; renderReplay(); }
}
function renderReplayChart(result) {
  const width = 900, height = 250, padX = 40, padY = 24, last = result.hours.length - 1;
  const x = (i) => padX + i * (width - padX * 2) / Math.max(1, last), y = (score) => height - padY - score * (height - padY * 2) / 100;
  const points = result.hours.map((hour, index) => `${x(index)},${y(hour.score)}`).join(' '), area = `${padX},${height - padY} ${points} ${x(last)},${height - padY}`;
  const peakIndex = result.hours.indexOf(result.peak), labelIndexes = [...new Set([0, 3, 6, 9, last].filter((index) => index <= last))];
  $('replay-chart').innerHTML = `<svg class="chart-svg" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none"><defs><linearGradient id="replayGradient" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d89b00" stop-opacity=".2"/><stop offset="1" stop-color="#d89b00" stop-opacity="0"/></linearGradient></defs>${[25,50,75].map((value) => `<line class="chart-grid" x1="${padX}" x2="${width-padX}" y1="${y(value)}" y2="${y(value)}"/>`).join('')}<line class="chart-threshold" x1="${padX}" x2="${width-padX}" y1="${y(60)}" y2="${y(60)}"/><polygon class="chart-area" style="fill:url(#replayGradient)" points="${area}"/><polyline class="chart-line" style="stroke:#d89b00" points="${points}"/><circle class="chart-dot" style="fill:#d89b00" cx="${x(peakIndex)}" cy="${y(result.peak.score)}" r="5"/>${labelIndexes.map((index) => `<text class="chart-label" x="${x(index)}" y="247" text-anchor="middle">${formatShortHour(result.hours[index].time)}</text>`).join('')}</svg>`;
}
function renderReplay() {
  populateReplaySelect();
  const item = REPLAY_CASES.find((entry) => entry.id === state.replaySelected), status = $('replay-status'), content = $('replay-content'), banner = $('replay-banner');
  if (!item) return;
  $('replay-banner-text').textContent = tr('replayBanner', { place: replayCaseName(item), date: formatReplayDate(item.night), people: tr('peoplePoisoned', { count: item.injured }) }); $('replay-source').href = item.source; banner.hidden = false;
  if (state.replayLoading) { status.textContent = tr('replayLoading'); status.className = 'replay-status'; status.hidden = false; content.hidden = true; return; }
  if (state.replayError) { status.textContent = tr('replayFailed', { message: state.replayError }); status.className = 'replay-status error'; status.hidden = false; content.hidden = true; return; }
  if (!state.replayResult || state.replayResult.item.id !== item.id) { status.textContent = tr('selectReplay'); status.className = 'replay-status'; status.hidden = false; content.hidden = true; return; }
  const result = state.replayResult, score = result.peak.score, risk = level(score); status.hidden = true; content.hidden = false;
  $('replay-chart-title').textContent = `${replayCaseName(item)} · ${formatReplayDate(item.night)}`; $('replay-device').textContent = deviceLabel(item.device); $('replay-equipment').textContent = item.equipment[state.language] || item.equipment.en;
  $('replay-score').textContent = Math.round(score); $('replay-risk-badge').textContent = levelLabel(score); $('replay-risk-badge').className = `risk-badge ${risk}`; $('replay-peak-time').textContent = formatShortHour(result.peak.time);
  const labels = COPY[state.language].factors; $('replay-factors').innerHTML = Object.entries(result.peak.factors).sort((a,b) => b[1]-a[1]).map(([key, value]) => `<div class="factor"><div class="factor-top"><span>${labels[key]}</span><strong>${Math.round(value * 100)}%</strong></div><div class="factor-track"><i style="width:${Math.round(value * 100)}%"></i></div></div>`).join('');
  renderReplayChart(result);
}
async function loadBacktest() {
  state.backtestLoading = true; state.backtestError = null; renderBacktest();
  try {
    if (window.BACKTEST_RESULTS) state.backtestData = window.BACKTEST_RESULTS;
    else state.backtestData = await fetchJson('https://raw.githubusercontent.com/dok1o/CO-Vision/Nura/model/backtest_results.json', 'Backtest data');
  } catch (error) { state.backtestError = error.message; }
  finally { state.backtestLoading = false; renderBacktest(); }
}
function backtestPlace(study) {
  const known = REPLAY_CASES.find((item) => item.id === study.id); if (known) return replayCaseName(known);
  if (study.place === 'Semey') return state.language === 'ru' ? 'Семей' : state.language === 'kk' ? 'Семей' : 'Semey';
  return study.place;
}
function caseMiniChart(study) {
  const values = [{ value: study.index, incident: true, label: formatReplayDate(study.night) }, ...study.controls.map((control) => ({ value: control.index, incident: false, label: formatReplayDate(control.night) }))];
  const width = 360, height = 120, top = 16, base = 94, gap = 12, barWidth = Math.min(42, (width - gap * (values.length + 1)) / values.length), total = values.length * barWidth + (values.length - 1) * gap, start = (width - total) / 2;
  const y = (value) => base - Math.min(value, 60) / 60 * (base - top);
  return `<svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none"><line x1="8" x2="${width-8}" y1="${base}" y2="${base}" stroke="#dfe4df"/><line x1="8" x2="${width-8}" y1="${y(35)}" y2="${y(35)}" stroke="#d89b00" stroke-dasharray="3 5" opacity=".45"/>${values.map((entry, index) => { const x = start + index * (barWidth + gap), barY = y(entry.value); return `<g><title>${entry.label}: ${entry.value.toFixed(1)}</title><rect x="${x}" y="${barY}" width="${barWidth}" height="${base-barY}" rx="3" fill="${entry.incident ? '#d89b00' : '#c9d0cb'}"/><text x="${x+barWidth/2}" y="${Math.max(10, barY-4)}" text-anchor="middle" fill="#17201b" font-size="9">${Math.round(entry.value)}</text><text x="${x+barWidth/2}" y="108" text-anchor="middle" fill="#68736c" font-size="7">${entry.incident ? 'CASE' : `C${index}`}</text></g>`; }).join('')}</svg>`;
}
function renderBacktest() {
  const status = $('backtest-status'), content = $('backtest-content');
  if (state.backtestLoading) { status.textContent = tr('backtestLoading'); status.className = 'replay-status'; status.hidden = false; content.hidden = true; return; }
  if (state.backtestError) { status.textContent = `${tr('backtestFailed')} ${state.backtestError}`; status.className = 'replay-status error'; status.hidden = false; content.hidden = true; return; }
  if (!state.backtestData) { status.textContent = tr('backtestLoading'); status.className = 'replay-status'; status.hidden = false; content.hidden = true; return; }
  const data = state.backtestData, caseMean = data.cases.mean_index.toFixed(1), controlMean = data.controls.mean_index.toFixed(1); status.hidden = true; content.hidden = false;
  $('backtest-case-mean').textContent = caseMean; $('backtest-control-mean').textContent = controlMean; $('backtest-summary').textContent = tr('backtestSummary', { cases: caseMean, controls: controlMean, n: data.cases.n });
  $('backtest-cases').innerHTML = data.studies.map((study) => `<article class="case-chart-card"><h3>${backtestPlace(study)}</h3><div class="case-chart-meta"><span>${formatReplayDate(study.night)}</span><a href="${study.source}" target="_blank" rel="noreferrer">${tr('openSource')}</a></div><div class="case-mini-chart">${caseMiniChart(study)}</div><div class="case-chart-legend"><span><i></i>${tr('incidentValue')}: ${study.index.toFixed(1)}</span><span><i></i>${tr('controlsValue')}: ${study.controls.length}</span></div></article>`).join('');
}
function eligibleForAlert(result) {
  return result.card ? result.card.should_alert === true && !result.saved :
    result.nightPeak.score >= 60 && result.ensemble?.nightRedPercent >= 60;
}
function eligibleAlerts() {
  return [...state.forecasts.values()].filter(eligibleForAlert);
}
function renderEmergency() {
  if (!$('emergency-list')) return;
  $('emergency-device').textContent = deviceLabel();
  const ordered = [...state.forecasts.values()].sort((a, b) => b.nightPeak.score - a.nightPeak.score);
  $('emergency-list').innerHTML = ordered.map((result, index) => {
    const score = result.nightPeak.score, confidence = result.ensemble?.nightRedPercent, canAlert = eligibleForAlert(result);
    const redHours = result.nightHours.filter((hour) => hour.score >= 60).length;
    return `<div class="emergency-row"><div class="emergency-rank"><b>${String(index + 1).padStart(2, '0')}</b><strong>${districtName(result.district)}</strong></div><strong class="emergency-score">${Math.round(score)}</strong><span class="risk-badge ${level(score)}">${levelLabel(score)}</span><span class="emergency-red-hours">${redHours}</span><span class="emergency-confidence">${Number.isFinite(confidence) ? tr('redAgreement', { value: Math.round(confidence) }) : tr('unavailable')}</span><span class="alert-rule ${canAlert ? 'yes' : 'no'}">${tr(canAlert ? 'alertYes' : 'alertNo')}</span><button type="button" class="row-alert-button" data-alert-district="${result.district.id}"${state.alertSending ? ' disabled' : ''}>${tr('sendAlert')}</button></div>`;
  }).join('');
  if ($('send-all-btn')) $('send-all-btn').disabled = state.alertSending;
  const status = $('alert-send-status');
  if (state.alertStatusKey) status.textContent = tr(state.alertStatusKey, state.alertStatusVars);
  else if (!alertServer()) status.textContent = tr('alertMissingConfig');
  else if (!eligibleAlerts().length) status.textContent = tr('alertNoEligible');
  else status.textContent = '';
  status.className = `alert-send-status ${state.alertStatusClass}`;
}
// Served by FastAPI (D7): the alert API is on the same origin, so no address is needed.
const sameOriginServer = /^https?:$/.test(browserLocation.protocol || '');
// The operator laptop (localhost) sends with one click. Through the public ngrok
// address the server answers 401 and the page asks once for ALERT_API_TOKEN.
async function postControl(url, body) {
  const send = (token) => fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', ...(token ? { 'X-Alert-Token': token } : {}) }, body: JSON.stringify(body) });
  let token = browserSession.getItem('co-vision-alert-token') || '', response = await send(token);
  if (response.status === 401) {
    token = (window.prompt(tr('alertTokenPrompt')) || '').trim();
    if (token) response = await send(token);
  }
  browserSession.setItem('co-vision-alert-token', response.status === 401 ? '' : token);
  return response;
}
function alertServer() {
  return (typeof document !== 'undefined' && $('alert-server').value.trim()) || (sameOriginServer ? browserLocation.origin : '');
}
function alertEndpoint(serverAddress) {
  const url = new URL(serverAddress);
  if (!url.pathname.endsWith('/api/alert')) url.pathname = `${url.pathname.replace(/\/$/, '')}/api/alert`;
  return url.toString();
}
// Contract (docs/CONTRACT.md › Alert API): one district per call; force:true is the manual dispatcher override.
function alertPayload(districtId) { return districtId ? { district: districtId, force: true } : { force: true }; }
function alertResultStatus(httpStatus, report = {}) {
  if (httpStatus === 401) return { key: 'alertBadToken', cls: 'error' };
  if (httpStatus === 503) return { key: 'alertNotConfigured', cls: 'error' };
  const sent = (report.telegram_sent || 0) + (report.push_sent || 0);
  return { key: 'alertSentCounts', cls: sent && !report.errors ? 'success' : 'error', vars: { telegram: report.telegram_sent || 0, push: report.push_sent || 0, errors: report.errors || 0 } };
}
async function sendAlert(districtId) {
  if (state.alertSending) return;
  const server = alertServer();
  if (!server) { state.alertStatusKey = 'alertMissingConfig'; state.alertStatusVars = {}; state.alertStatusClass = 'error'; renderEmergency(); return; }
  if (!sameOriginServer) browserStorage.setItem('co-vision-alert-server', server);
  const result = districtId && state.forecasts.get(districtId), name = result ? districtName(result.district) : (districtId || tr('telegramAll'));
  state.alertSending = true; state.alertStatusKey = 'alertSending'; state.alertStatusVars = {}; state.alertStatusClass = ''; renderEmergency();
  try {
    const response = await postControl(alertEndpoint(server), alertPayload(districtId));
    if (response.status === 403) { state.alertStatusKey = 'alertOriginDenied'; state.alertStatusVars = {}; state.alertStatusClass = 'error'; return; }
    if (!response.ok && ![401, 503].includes(response.status)) throw new Error(`HTTP ${response.status}${response.statusText ? ` ${response.statusText}` : ''}`);
    const outcome = alertResultStatus(response.status, response.ok ? await response.json() : {});
    state.alertStatusKey = outcome.key; state.alertStatusVars = { district: name, ...outcome.vars }; state.alertStatusClass = outcome.cls;
  } catch (error) {
    state.alertStatusKey = 'alertFailed'; state.alertStatusVars = { message: error.message }; state.alertStatusClass = 'error';
  } finally { state.alertSending = false; renderEmergency(); }
}
function telegramServer() {
  return $('telegram-server').value.trim() || (sameOriginServer ? browserLocation.origin : '');
}
function telegramTestEndpoint(serverAddress) {
  const url = new URL(serverAddress);
  if (!url.pathname.endsWith('/api/telegram-test')) url.pathname = `${url.pathname.replace(/\/$/, '')}/api/telegram-test`;
  return url.toString();
}
function populateTelegramDistrict() {
  const select = $('telegram-district'), current = select.value;
  select.innerHTML = `<option value="">${tr('telegramAll')}</option>${DISTRICTS.map((district) => `<option value="${district.id}">${districtName(district)}</option>`).join('')}`;
  select.value = current;
}
function renderTelegramStatus(key = null, vars = {}, cls = '') {
  const status = $('telegram-status');
  status.textContent = key ? tr(key, vars) : '';
  status.className = `alert-send-status ${cls}`;
  document.querySelectorAll('[data-telegram-status]').forEach((button) => { button.disabled = state.telegramSending; });
}
async function sendTelegramStatus(status) {
  if (state.telegramSending) return;
  const server = telegramServer();
  if (!server) { renderTelegramStatus('alertMissingConfig', {}, 'error'); return; }
  if (!sameOriginServer) browserStorage.setItem('co-vision-alert-server', server);
  state.telegramSending = true; renderTelegramStatus('telegramSending');
  try {
    const district = $('telegram-district').value || null;
    const response = await postControl(telegramTestEndpoint(server), { status, district });
    if (response.status === 403) { renderTelegramStatus('alertOriginDenied', {}, 'error'); return; }
    if (response.status === 401) { renderTelegramStatus('alertBadToken', {}, 'error'); return; }
    if (response.status === 503) { renderTelegramStatus('alertNotConfigured', {}, 'error'); return; }
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const report = await response.json();
    renderTelegramStatus('telegramSent', { sent: report.telegram_sent || 0, errors: report.errors || 0 }, report.errors ? 'error' : 'success');
  } catch (error) { renderTelegramStatus('alertFailed', { message: error.message }, 'error'); }
  finally { state.telegramSending = false; document.querySelectorAll('[data-telegram-status]').forEach((button) => { button.disabled = false; }); }
}
function populateExpertDistrict() {
  const select = $('expert-district'), current = select.value || state.selected;
  select.innerHTML = DISTRICTS.map((district) => `<option value="${district.id}">${districtName(district)}</option>`).join('');
  select.value = current;
}
function expertValue(value, digits = 1, suffix = '') {
  return Number.isFinite(Number(value)) ? `${Number(value).toFixed(digits)}${suffix}` : '—';
}
function chartPath(values, x, y) {
  return values.map((value, index) => `${index ? 'L' : 'M'}${x(index).toFixed(1)},${y(Number(value)).toFixed(1)}`).join(' ');
}
function expertChartLabels(hours, x, baseline) {
  return [0, 12, 24, 36, hours.length - 1].filter((value, index, all) => value >= 0 && value < hours.length && all.indexOf(value) === index)
    .map((index) => `<text x="${x(index)}" y="${baseline}" text-anchor="middle">${formatShortHour(hours[index].time)}</text>`).join('');
}
function atmosphereChart(hours) {
  const width = 760, height = 245, left = 44, right = 42, top = 20, bottom = 34;
  const x = (index) => left + index * (width - left - right) / Math.max(1, hours.length - 1);
  const temperatures = hours.flatMap((row) => [Number(row.temperature_2m), Number(row.temperature_850hPa)]).filter(Number.isFinite);
  const minTemp = Math.floor(Math.min(...temperatures) - 2), maxTemp = Math.ceil(Math.max(...temperatures) + 2);
  const yTemp = (value) => top + (maxTemp - value) / Math.max(1, maxTemp - minTemp) * (height - top - bottom);
  const yHumidity = (value) => top + (100 - value) / 100 * (height - top - bottom);
  const grids = [0, .25, .5, .75, 1].map((ratio) => { const y = top + ratio * (height - top - bottom), temp = Math.round(maxTemp - ratio * (maxTemp - minTemp)), humidity = Math.round(100 - ratio * 100); return `<line x1="${left}" x2="${width-right}" y1="${y}" y2="${y}"/><text x="${left-8}" y="${y+3}" text-anchor="end">${temp}°</text><text x="${width-right+8}" y="${y+3}">${humidity}%</text>`; }).join('');
  const humidityArea = `${left},${height-bottom} ${hours.map((row, index) => `${x(index)},${yHumidity(Number(row.relative_humidity_2m))}`).join(' ')} ${width-right},${height-bottom}`;
  return `<svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none"><g class="expert-grid">${grids}</g><polygon class="humidity-area" points="${humidityArea}"/><path class="expert-line temp-line" d="${chartPath(hours.map((row) => row.temperature_2m), x, yTemp)}"/><path class="expert-line upper-line" d="${chartPath(hours.map((row) => row.temperature_850hPa), x, yTemp)}"/><g class="expert-axis-labels">${expertChartLabels(hours, x, height-8)}</g></svg>`;
}
function windChart(hours) {
  const width = 760, height = 245, left = 42, right = 18, top = 20, bottom = 34;
  const x = (index) => left + index * (width - left - right) / Math.max(1, hours.length - 1);
  const maxValue = Math.max(5, Math.ceil(Math.max(...hours.flatMap((row) => [Number(row.wind_speed_10m), Number(row.wind_gusts_10m)]).filter(Number.isFinite)) / 5) * 5);
  const y = (value) => top + (maxValue - value) / maxValue * (height - top - bottom);
  const grids = [0, .25, .5, .75, 1].map((ratio) => { const gridY = top + ratio * (height - top - bottom), value = Math.round(maxValue - ratio * maxValue); return `<line x1="${left}" x2="${width-right}" y1="${gridY}" y2="${gridY}"/><text x="${left-8}" y="${gridY+3}" text-anchor="end">${value}</text>`; }).join('');
  const gustArea = `${left},${height-bottom} ${hours.map((row, index) => `${x(index)},${y(Number(row.wind_gusts_10m))}`).join(' ')} ${width-right},${height-bottom}`;
  return `<svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none"><g class="expert-grid">${grids}</g><polygon class="gust-area" points="${gustArea}"/><path class="expert-line gust-line" d="${chartPath(hours.map((row) => row.wind_gusts_10m), x, y)}"/><path class="expert-line wind-line" d="${chartPath(hours.map((row) => row.wind_speed_10m), x, y)}"/><g class="expert-axis-labels">${expertChartLabels(hours, x, height-8)}</g><text class="chart-unit" x="8" y="12">m/s</text></svg>`;
}
function polarPoint(cx, cy, radius, degrees) {
  const radians = (degrees - 90) * Math.PI / 180;
  return { x: cx + radius * Math.cos(radians), y: cy + radius * Math.sin(radians) };
}
function windRose(hours) {
  const names = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
  const sectors = names.map((name) => ({ name, count: 0, speed: 0 }));
  hours.forEach((row) => {
    const direction = Number(row.wind_direction_10m), speed = Number(row.wind_speed_10m);
    if (!Number.isFinite(direction) || !Number.isFinite(speed)) return;
    const sector = sectors[Math.floor(((direction + 22.5) % 360) / 45)]; sector.count += 1; sector.speed += speed;
  });
  sectors.forEach((sector) => { sector.average = sector.count ? sector.speed / sector.count : 0; });
  const maxCount = Math.max(1, ...sectors.map((sector) => sector.count)), maxSpeed = Math.max(1, ...sectors.map((sector) => sector.average));
  const cx = 150, cy = 150, outer = 108;
  const rings = [27, 54, 81, 108].map((radius) => `<circle cx="${cx}" cy="${cy}" r="${radius}"/>`).join('');
  const spokes = names.map((name, index) => { const end = polarPoint(cx, cy, outer, index * 45), label = polarPoint(cx, cy, outer + 18, index * 45); return `<line x1="${cx}" y1="${cy}" x2="${end.x}" y2="${end.y}"/><text x="${label.x}" y="${label.y+4}" text-anchor="middle">${name}</text>`; }).join('');
  const petals = sectors.map((sector, index) => { const radius = 16 + sector.count / maxCount * (outer - 16), start = polarPoint(cx, cy, radius, index * 45 - 18), end = polarPoint(cx, cy, radius, index * 45 + 18), opacity = (.28 + sector.average / maxSpeed * .58).toFixed(2), share = Math.round(sector.count / Math.max(1, hours.length) * 100); return `<path d="M${cx},${cy} L${start.x},${start.y} A${radius},${radius} 0 0 1 ${end.x},${end.y} Z" fill="rgba(37,94,145,${opacity})"><title>${sector.name}: ${share}% · ${sector.average.toFixed(1)} m/s</title></path>`; }).join('');
  const prevailing = sectors.reduce((best, sector) => sector.count > best.count ? sector : best, sectors[0]);
  return { svg: `<svg viewBox="0 0 300 300"><g class="wind-rose-grid">${rings}${spokes}</g><g class="wind-rose-petals">${petals}</g><circle class="wind-rose-centre" cx="${cx}" cy="${cy}" r="5"/></svg>`, prevailing, share: Math.round(prevailing.count / Math.max(1, hours.length) * 100) };
}
function renderExpertVisuals(hours) {
  $('expert-atmosphere-chart').innerHTML = atmosphereChart(hours);
  $('expert-wind-chart').innerHTML = windChart(hours);
  const rose = windRose(hours); $('expert-wind-rose').innerHTML = rose.svg;
  $('expert-wind-rose-note').textContent = tr('expertWindRoseNote', { direction: rose.prevailing.name, share: rose.share, speed: rose.prevailing.average.toFixed(1) });
}
function clearExpertVisuals() {
  ['expert-atmosphere-chart', 'expert-wind-chart', 'expert-wind-rose'].forEach((id) => { $(id).innerHTML = ''; });
  $('expert-wind-rose-note').textContent = '';
}
async function loadExpertWeather() {
  state.expertLoading = true; state.expertError = null; renderExpert();
  try { state.expertRows = await fetchDeterministicForecasts(); }
  catch (error) { console.warn('Expert weather unavailable', error); state.expertError = error.message; }
  finally { state.expertLoading = false; renderExpert(); }
}
function renderExpert() {
  if (!$('expert-rows')) return;
  populateExpertDistrict();
  if (state.expertLoading) { $('expert-summary').innerHTML = `<p>${tr('expertLoading')}</p>`; $('expert-rows').innerHTML = ''; clearExpertVisuals(); return; }
  if (state.expertError) { $('expert-summary').innerHTML = `<p class="expert-error">${tr('expertFailed')}</p>`; $('expert-rows').innerHTML = ''; clearExpertVisuals(); return; }
  const districtId = $('expert-district').value, districtIndex = DISTRICTS.findIndex((item) => item.id === districtId);
  const result = state.expertRows?.[districtIndex] ? analyseForecast(DISTRICTS[districtIndex], state.expertRows[districtIndex], state.device) : state.forecasts.get(districtId);
  if (!result || !result.hours.some((row) => Number.isFinite(Number(row.temperature_2m)))) { $('expert-summary').innerHTML = `<p>${tr('expertLoading')}</p>`; $('expert-rows').innerHTML = ''; clearExpertVisuals(); return; }
  const hours = result.hours, minTemp = Math.min(...hours.map((row) => Number(row.temperature_2m)).filter(Number.isFinite));
  const maxHumidity = Math.max(...hours.map((row) => Number(row.relative_humidity_2m)).filter(Number.isFinite));
  const maxGust = Math.max(...hours.map((row) => Number(row.wind_gusts_10m)).filter(Number.isFinite));
  $('expert-summary').innerHTML = [
    [tr('expertNightPeak'), `${Math.round(result.nightPeak.score)}/100`],
    [tr('expertMinTemp'), expertValue(minTemp, 1, ' °C')],
    [tr('expertMaxHumidity'), expertValue(maxHumidity, 0, '%')],
    [tr('expertMaxWind'), expertValue(maxGust, 1, ' m/s')],
  ].map(([label, value]) => `<article><span>${label}</span><strong>${value}</strong></article>`).join('');
  renderExpertVisuals(hours);
  $('expert-rows').innerHTML = hours.map((row) => `<tr><td>${formatHour(row.time)}</td><td>${expertValue(row.temperature_2m)}</td><td>${expertValue(row.temperature_850hPa)}</td><td>${expertValue(row.relative_humidity_2m, 0, '%')}</td><td>${expertValue(row.wind_speed_10m)}</td><td>${Number.isFinite(Number(row.wind_direction_10m)) ? `${Math.round(Number(row.wind_direction_10m))}°` : '—'}</td><td>${expertValue(row.wind_gusts_10m)}</td><td>${expertValue(row.weather_code, 0)}</td><td><strong>${Math.round(row.score)}</strong></td><td><span class="risk-badge ${level(row.score)}">${levelLabel(row.score)}</span></td></tr>`).join('');
}
function populateDistrictSelect() {
  const select = $('district-select');
  select.innerHTML = DISTRICTS.map((district) => `<option value="${district.id}">${districtName(district)} ${tr('districtSuffix')}</option>`).join('');
  select.value = state.selected;
}

function mapStyle(feature) {
  const result = state.forecasts.get(feature.properties.id), risk = result ? level(result.peak.score) : 'empty';
  const selected = feature.properties.id === state.selected;
  return { color: selected ? '#17201b' : '#ffffff', weight: selected ? 3.5 : 2, opacity: 1, fillColor: COLORS[risk], fillOpacity: result ? .68 : .28 };
}
function updateMap() {
  if (!state.geoLayer) return;
  state.geoLayer.eachLayer((layer) => {
    const id = layer.feature.properties.id, result = state.forecasts.get(id), district = DISTRICTS.find((item) => item.id === id);
    layer.setStyle(mapStyle(layer.feature));
    const tooltip = result ? `<strong>${districtName(district)}</strong><span>${Math.round(result.peak.score)}/100 · ${levelLabel(result.peak.score)}</span>` : `<strong>${districtName(district)}</strong>`;
    layer.setTooltipContent(tooltip);
    if (id === state.selected) layer.bringToFront();
  });
}
async function initMap() {
  const container = $('district-map');
  if (!window.L) { container.innerHTML = `<div class="map-loading">${tr('mapUnavailable')}</div>`; return; }
  let districtData = window.ALMATY_DISTRICTS;
  if (!districtData) {
    try {
      districtData = await fetch('https://raw.githubusercontent.com/dok1o/CO-Vision/elmir/web/data/almaty-districts.geojson').then((response) => {
        if (!response.ok) throw new Error(`Boundary data returned ${response.status}`);
        return response.json();
      });
    } catch (error) {
      console.warn('District boundaries unavailable', error);
      container.innerHTML = `<div class="map-loading">${tr('mapUnavailable')}</div>`;
      return;
    }
  }
  container.innerHTML = '';
  state.map = L.map(container, { zoomControl: false, attributionControl: false, minZoom: 9, maxZoom: 15 });
  L.control.zoom({ position: 'topright' }).addTo(state.map);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '&copy; OpenStreetMap contributors' }).addTo(state.map);
  state.geoLayer = L.geoJSON(districtData, {
    style: mapStyle,
    onEachFeature: (feature, layer) => {
      state.districtLayers.set(feature.properties.id, layer);
      layer.bindTooltip('', { permanent: true, className: 'district-map-label', direction: 'center' });
      layer.on({
        click: () => selectDistrict(feature.properties.id),
        mouseover: () => layer.setStyle({ weight: 3.5, color: '#17201b', fillOpacity: .8 }),
        mouseout: () => layer.setStyle(mapStyle(feature)),
      });
    },
  }).addTo(state.map);
  state.map.fitBounds(state.geoLayer.getBounds(), { padding: [20, 20] });
  updateMap();
}
function selectDistrict(id) {
  state.selected = id; $('district-select').value = id; renderAll();
}

function strongestFactors(factors) { return Object.entries(factors).sort((a, b) => b[1] - a[1]).filter(([, value]) => value > .18).slice(0, 2); }
function whatText(result) {
  const strongest = strongestFactors(result.peak.factors);
  if (!strongest.length) return tr('noStrongDriver');
  const text = strongest.map(([key]) => COPY[state.language].factorPhrases[key]).join(COPY[state.language].joiner);
  return text.charAt(0).toUpperCase() + text.slice(1) + '.';
}
function whenText(result) {
  const highHours = result.nightHours.filter((row) => row.score >= 60), watchHours = result.nightHours.filter((row) => row.score >= 35), hours = highHours.length ? highHours : watchHours;
  if (!hours.length) return tr('noElevated');
  return tr('dangerWindow', { level: highHours.length ? tr('high') : tr('watch'), start: formatHour(hours[0].time), end: formatShortHour(hours[hours.length - 1].time), peak: formatHour(result.nightPeak.time) });
}
function actionText(score) { return tr(score >= 60 ? 'actionHigh' : score >= 35 ? 'actionWatch' : 'actionLow'); }

function modelResult(district, card) {
  if (card.source !== 'model' || !Array.isArray(card.hourly) || !card.hourly.length) throw new Error('Real model card unavailable');
  const factors = { ...card.factors, inversion: card.factors.inv }; delete factors.inv;
  const hours = card.hourly.map(h => ({time: h.time, score: h.index, factors}));
  const peak = hours.find(h => h.time === card.peak_time) || hours.reduce((a,b) => a.score > b.score ? a : b);
  return {district, card, hours, peak, nightHours: hours, nightPeak: peak,
    highHours: hours.filter(h => h.score >= 60), watchHours: hours.filter(h => h.score >= 35),
    ensemble: card.confidence === null ? null : {nightRedPercent: card.confidence * 100}};
}
async function loadModelCards() {
  const key = `co-vision-model-${state.device}`, today = almatyDateString();
  let cards, offline = false;
  try {
    cards = await Promise.all(DISTRICTS.map(d => fetchJson(`/api/risk?district=${d.names.en}&device=${state.device}`, 'Python model')));
    cards.forEach((c,i) => modelResult(DISTRICTS[i],c));
    browserStorage.setItem(key, JSON.stringify(cards));
  } catch(error) {
    console.warn('Python model unavailable', error);
    cards = JSON.parse(browserStorage.getItem(key) || 'null'); offline = true;
    if (!cards || cards.length !== 8) throw error;
  }
  state.forecasts.clear();
  cards.forEach((c,i) => state.forecasts.set(DISTRICTS[i].id, {...modelResult(DISTRICTS[i],c), saved: offline}));
  state.lastUpdated = new Date(cards[0].forecast_retrieved_utc); state.demo = false;
  COPY.en.modelSource = COPY.ru.modelSource = COPY.kk.modelSource = offline || cards.some(c => c.weather_expired)
    ? `Offline — saved Python model for ${cards[0].night}; retrieved ${cards[0].forecast_retrieved_utc}.`
    : `Python model v0 · GFS 31 · night ${cards[0].night} (20:00–08:00 Almaty).`;
  state.bannerKey = 'modelSource'; state.bannerVars = {};
}
function renderDetails(result) {
  const score = result.peak.score, risk = level(score);
  document.querySelector('[data-i18n="forecastPeak"]').textContent = result.card ? 'Night peak' : '48-hour peak';
  document.querySelector('[data-i18n="timelineLabel"]').textContent = result.card ? 'Model night · 20:00–08:00 Almaty' : '48-hour browser outlook';
  $('risk-score').textContent = Math.round(score); $('risk-badge').textContent = levelLabel(score); $('risk-badge').className = `risk-badge ${risk}`;
  $('peak-time').textContent = formatHour(result.peak.time); $('what-text').textContent = whatText(result); $('when-text').textContent = whenText(result); $('action-text').textContent = actionText(score);
  $('ensemble-bar').hidden = Boolean(result.card);
  document.querySelector('.ensemble-legend').hidden = Boolean(result.card);
  if (result.card) {
    const c = result.card;
    $('what-text').textContent = c.what; $('action-text').textContent = c.action;
    $('when-text').textContent = c.window?.length ? c.red_hours.map(t => formatHour(t)).join(', ') : 'No red hour in this model night.';
    $('confidence-text').textContent = c.confidence === null ? 'Ensemble incomplete; agreement unavailable.' : `${c.ensemble.red} of ${c.ensemble.expected} GFS weather scenarios reach red. This is not poisoning probability.`;
  } else if (result.ensemble) {
    const { memberCount, percentages, elevatedPercent, highPercent } = result.ensemble;
    $('confidence-text').textContent = tr('confidence', { count: memberCount, elevated: Math.round(elevatedPercent), high: Math.round(highPercent) });
    $('ensemble-low').style.width = `${percentages.low}%`; $('ensemble-watch').style.width = `${percentages.medium}%`; $('ensemble-high').style.width = `${percentages.high}%`;
    $('ensemble-low-label').textContent = `${Math.round(percentages.low)}%`; $('ensemble-watch-label').textContent = `${Math.round(percentages.medium)}%`; $('ensemble-high-label').textContent = `${Math.round(percentages.high)}%`;
  } else {
    $('confidence-text').textContent = tr('confidenceUnavailable');
    ['ensemble-low', 'ensemble-watch', 'ensemble-high'].forEach((id) => { $(id).style.width = '0'; });
    ['ensemble-low-label', 'ensemble-watch-label', 'ensemble-high-label'].forEach((id) => { $(id).textContent = '--'; });
  }
}
function renderCitySummary() {
  const all = [...state.forecasts.values()]; if (!all.length) return;
  const top = all.reduce((best, item) => item.peak.score > best.peak.score ? item : best, all[0]);
  const topLevel = level(top.peak.score), elevated = all.filter((item) => item.peak.score >= 35).length;
  $('city-risk-number').textContent = Math.round(top.peak.score); $('city-risk-label').textContent = levelLabel(top.peak.score); $('city-status-dot').style.background = COLORS[topLevel];
  $('city-risk-window').textContent = tr('peakAt', { district: districtName(top.district), time: formatHour(top.peak.time) }); $('peak-district').textContent = districtName(top.district); $('elevated-count').textContent = elevated;
}
function renderChart(result) {
  const width = 900, height = 210, padX = 34, padY = 18;
  const x = (i) => padX + i * (width - padX * 2) / (result.hours.length - 1), y = (score) => height - padY - score * (height - padY * 2) / 100;
  const points = result.hours.map((h, i) => `${x(i)},${y(h.score)}`).join(' '), area = `${padX},${height - padY} ${points} ${x(result.hours.length - 1)},${height - padY}`;
  const peakIndex = result.hours.indexOf(result.peak), labels = [...new Set([0, Math.floor(result.hours.length/2), result.hours.length-1])].map((i) => `<text class="chart-label" x="${x(i)}" y="205" text-anchor="middle">${formatHour(result.hours[i].time)}</text>`).join('');
  $('timeline-chart').innerHTML = `<svg class="chart-svg" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none"><defs><linearGradient id="chartGradient" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#17824f" stop-opacity=".16"/><stop offset="1" stop-color="#17824f" stop-opacity="0"/></linearGradient></defs>${[25,50,75].map(v=>`<line class="chart-grid" x1="${padX}" x2="${width-padX}" y1="${y(v)}" y2="${y(v)}"/>`).join('')}<line class="chart-threshold" x1="${padX}" x2="${width-padX}" y1="${y(60)}" y2="${y(60)}"/><polygon class="chart-area" points="${area}"/><polyline class="chart-line" points="${points}"/><circle class="chart-dot" cx="${x(peakIndex)}" cy="${y(result.peak.score)}" r="5"/>${labels}</svg>`;
}
function renderFactors(result) {
  const labels = COPY[state.language].factors;
  if (result.card) {
    $('factor-bars').innerHTML = Object.entries(result.card.contributions).map(([k,v]) => `<div class="factor"><div class="factor-top"><span>${labels[k === 'inv' ? 'inversion' : k]}</span><strong>${v.toFixed(2)} points</strong></div><div class="factor-track"><i style="width:${v}%"></i></div></div>`).join(''); return;
  }
  $('factor-bars').innerHTML = Object.entries(result.peak.factors).sort((a,b) => b[1]-a[1]).map(([key, value]) => `<div class="factor"><div class="factor-top"><span>${labels[key]}</span><strong>${Math.round(value * 100)}%</strong></div><div class="factor-track"><i style="width:${Math.round(value * 100)}%"></i></div></div>`).join('');
}
function renderAll() {
  updateMap(); renderCitySummary();
  const result = state.forecasts.get(state.selected); if (!result) return;
  renderDetails(result); renderChart(result); renderFactors(result);
  if (state.lastUpdated) $('updated-at').textContent = tr('updated', { time: formatClock(state.lastUpdated) });
  if (state.activeView === 'emergency') renderEmergency();
  if (state.activeView === 'expert') renderExpert();
}
function renderBanner() {
  const banner = $('status-banner');
  if (!state.bannerKey) { banner.hidden = true; return; }
  banner.textContent = tr(state.bannerKey, state.bannerVars); banner.hidden = false;
}
function updateCountdown() {
  if (!state.nextRefreshAt) { $('countdown').textContent = '30:00'; return; }
  const remaining = Math.max(0, state.nextRefreshAt.getTime() - Date.now()), minutes = Math.floor(remaining / 60000), seconds = Math.floor((remaining % 60000) / 1000);
  $('countdown').textContent = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
  if (remaining === 0 && !state.loading) loadForecasts({ silent: true });
}
function scheduleRefresh() {
  clearTimeout(state.refreshTimer); state.nextRefreshAt = new Date(Date.now() + REFRESH_INTERVAL_MS);
  state.refreshTimer = setTimeout(() => loadForecasts({ silent: true }), REFRESH_INTERVAL_MS); updateCountdown();
}

async function loadForecasts({ silent = false } = {}) {
  if (state.loading) return;
  state.loading = true; $('refresh-btn').classList.add('loading'); if (!silent) { state.bannerKey = null; state.bannerVars = {}; renderBanner(); }
  try {
    try { await loadModelCards(); return; } catch (error) { console.warn('Using browser estimate', error); }
    state.deterministicRows = await fetchDeterministicForecasts(); state.ensembleRows = []; state.cachedEnsembles = {}; state.bannerKey = null; state.bannerVars = {};
    try { state.ensembleRows = await fetchEnsembleForecasts(); }
    catch (error) { console.warn('Ensemble unavailable', error); state.bannerKey = 'ensembleWarning'; }
    state.cachedEnsembles = buildCachedEnsembles(); rebuildForecasts(); state.demo = false; state.lastUpdated = new Date(); saveForecastCache(state.lastUpdated);
  } catch (error) {
    console.warn('Live data unavailable', error);
    const cache = loadForecastCache();
    if (cache) {
      state.deterministicRows = cache.deterministicRows; state.ensembleRows = []; state.cachedEnsembles = cache.ensembleSummaries; state.lastUpdated = cache.savedAt; state.demo = false;
      state.bannerKey = 'offlineWarning'; state.bannerVars = { time: formatClock(cache.savedAt) }; rebuildForecasts();
    } else {
      state.demo = true; state.bannerKey = 'demoWarning'; state.bannerVars = {}; state.lastUpdated = new Date();
      state.deterministicRows = DISTRICTS.map((_, districtIndex) => demoRows(districtIndex));
      state.ensembleRows = DISTRICTS.map((_, districtIndex) => ENSEMBLE_MEMBER_SUFFIXES.map((__, memberIndex) => demoRows(districtIndex, memberIndex)));
      state.cachedEnsembles = {}; rebuildForecasts();
    }
  } finally {
    state.loading = false; $('refresh-btn').classList.remove('loading'); if (state.forecasts.size && ![...state.forecasts.values()][0].card) {
      COPY.en.browserSource = COPY.ru.browserSource = COPY.kk.browserSource = 'Browser estimate — Python model unavailable. ' + (state.bannerKey ? tr(state.bannerKey, state.bannerVars) : '');
      state.bannerKey = 'browserSource'; state.bannerVars = {};
      state.forecasts.forEach(r => { r.ensemble = null; });
    }
    renderBanner(); renderAll(); scheduleRefresh();
  }
}

function init() {
  const savedDevice = browserStorage.getItem('co-vision-device'); if (DEVICES[savedDevice]) state.device = savedDevice;
  document.querySelectorAll('[data-lang]').forEach((button) => button.addEventListener('click', () => setLanguage(button.dataset.lang)));
  document.querySelectorAll('[data-device]').forEach((button) => button.addEventListener('click', () => setDevice(button.dataset.device)));
  document.querySelectorAll('[data-view]').forEach((button) => button.addEventListener('click', () => setView(button.dataset.view)));
  $('district-select').addEventListener('change', (event) => selectDistrict(event.target.value)); $('refresh-btn').addEventListener('click', () => loadForecasts());
  $('replay-select').addEventListener('change', (event) => loadReplay(event.target.value));
  $('alert-server').value = browserStorage.getItem('co-vision-alert-server') || '';
  $('telegram-server').value = browserStorage.getItem('co-vision-alert-server') || '';
  $('alert-server').addEventListener('input', () => { state.alertStatusKey = null; renderEmergency(); }); $('emergency-list').addEventListener('click', (event) => { const button = event.target.closest('[data-alert-district]'); if (button) sendAlert(button.dataset.alertDistrict); });
  document.querySelectorAll('[data-telegram-status]').forEach((button) => button.addEventListener('click', () => sendTelegramStatus(button.dataset.telegramStatus)));
  $('send-all-btn').addEventListener('click', () => sendAlert(null));
  $('expert-district').addEventListener('change', renderExpert);
  if (sameOriginServer) { $('alert-server-row').style.display = 'none'; $('telegram-server-row').style.display = 'none'; }
  applyTranslations(); initMap();
  state.countdownTimer = setInterval(updateCountdown, 1000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden && state.nextRefreshAt && Date.now() >= state.nextRefreshAt.getTime()) loadForecasts({ silent: true }); });
  loadForecasts();
}

if (typeof document !== 'undefined') init();
if (typeof module !== 'undefined') module.exports = { RISK_WEIGHTS, DEVICES, REPLAY_CASES, draftPressure, scoreHour, frostRunForDate, alertEndpoint, alertPayload, alertResultStatus, archiveParams, rowsFromHourly, analyseReplay, modelResult, atmosphereChart, windChart, windRose };
