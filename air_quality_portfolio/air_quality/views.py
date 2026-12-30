# Importa la función "render" para mezclar datos de Python con HTML (PythonのデータをHTMLに混（ま）ぜて描画（びょうが）するrender関数（かんすう）を読み込（よみこ）む)
from django.shortcuts import render

# Importa los modelos City y AirQualityReading desde models.py de esta app (同（おな）じアプリのmodels.pyからCityとAirQualityReadingモデルを読み込（よみこ）む)
from .models import AirQualityReading, City


# Define la vista "home" que recibe la petición HTTP del navegador (ブラウザからのHTTPリクエストを受（う）け取（と）るhomeビューを定義（ていぎ）する)
def home(request):
    # "request.GET.get('city')" lee el valor "?city=..." de la URL, o None si no viene en la URL (URLの「?city=...」の値（あたい）を取得（しゅとく）する。なければNone)
    selected_city_id = request.GET.get('city')

    # Obtiene todas las ciudades ordenadas alfabéticamente para rellenar el desplegable <select> (プルダウン用（よう）に全都市（ぜんとし）を名前順（なまえじゅん）で取得（しゅとく）する)
    all_cities = City.objects.order_by('name')

    # Prepara la consulta base con precarga de lecturas para evitar consultas repetidas (余分（よぶん）なDB検索（けんさく）を減（へ）らすため関連（かんれん）履歴（りれき）を先読（さきよ）みする基本（きほん）クエリ)
    cities_qs = City.objects.prefetch_related('readings').order_by('name')

    # Variable para guardar el historial de lecturas solo si el usuario filtró una ciudad (都市（とし）で絞（しぼ）り込（こ）んだ場合（ばあい）のみ測定履歴（そくていりれき）を入（い）れる変数（へんすう）)
    history_readings = []

    # Comprueba si el usuario envió un ID de ciudad no vacío (空（から）ではない都市（とし）IDが送（おく）られたか確認（かくにん）する)
    if selected_city_id:
        # Filtra el QuerySet para quedarse solo con la ciudad cuyo id coincide (idが一致（いっち）する都市（とし）だけにクエリを絞（しぼ）り込（こ）む)
        cities_qs = cities_qs.filter(id=selected_city_id)

        # Busca las últimas 20 lecturas de esa ciudad ordenadas de más nueva a más antigua (その都市（とし）の最新（さいしん）20件（けん）の測定履歴（そくていりれき）を新（あたら）しい順（じゅん）に取得（しゅとく）する)
        history_readings = (
            AirQualityReading.objects.filter(city_id=selected_city_id)
            .order_by('-recorded_at')[:20]
        )

    # Crea la lista de filas para la tabla principal (メインの表（ひょう）用（よう）の行（ぎょう）リストを作（つく）る)
    city_rows = []

    # Recorre cada ciudad resultante del filtro (フィルター後（ご）の各都市（かくとし）を順番（じゅんばん）に処理（しょり）する)
    for city in cities_qs:
        # Obtiene la lectura más reciente de la ciudad usando orden descendente por fecha (日時（にちじ）の降順（こうじゅん）で最新（さいしん）の測定値（そくていち）を取得（しゅとく）する)
        latest_reading = city.readings.order_by('-recorded_at').first()

        # Guarda la ciudad y su última lectura dentro de un diccionario (都市（とし）と最新（さいしん）の測定値（そくていち）を辞書（じしょ）にして追加（ついか）する)
        city_rows.append({
            'city': city,
            'latest': latest_reading,
        })

    # Empaqueta todos los datos que necesitará la plantilla HTML (HTMLテンプレートで使（つか）う全（すべ）ての変数をまとめる)
    context = {
        'all_cities': all_cities,
        'selected_city_id': str(selected_city_id) if selected_city_id else '',
        'city_rows': city_rows,
        'history_readings': history_readings,
    }

    # Renderiza home.html con los datos del contexto y devuelve la respuesta (コンテキストを使（つか）ってhome.htmlを描画（びょうが）し、レスポンスを返（かえ）す)
    return render(request, 'air_quality/home.html', context)
