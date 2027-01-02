# Importa "json" para convertir listas de Python a texto JSON seguro para JavaScript (PythonのリストをJavaScriptで安全（あんぜん）に扱（あつか）えるJSON文字列（もじれつ）へ変換（へんかん）するjsonモジュールを読み込（よみこ）む)
import json

# Importa la función "render" para mezclar datos de Python con HTML (PythonのデータをHTMLに混（ま）ぜて描画（びょうが）するrender関数（かんすう）を読み込（よみこ）む)
from django.shortcuts import render

# Importa los modelos City y AirQualityReading desde models.py de esta app (同（おな）じアプリのmodels.pyからCityとAirQualityReadingモデルを読み込（よみこ）む)
from .models import AirQualityReading, City

# Importa "JsonResponse" para devolver respuestas en formato JSON desde Django (DjangoからJSON形式（けいしき）のレスポンスを返（かえ）すためJsonResponseを読み込（よみこ）む)
from django.http import JsonResponse

# Importa "get_object_or_404" para devolver 404 si una ciudad no existe (都市（とし）が存在（そんざい）しない場合（ばあい）に404を返（かえ）すためget_object_or_404を読み込（よみこ）む)
from django.shortcuts import get_object_or_404


# Define la vista "home" que recibe la petición HTTP del navegador (ブラウザからのHTTPリクエストを受（う）け取（と）るhomeビューを定義（ていぎ）する)
def home(request):
    # "request.GET.get('city')" lee el valor "?city=..." de la URL, o None si no viene en la URL (URLの「?city=...」の値（あたい）を取得（しゅとく）する。なければNone)
    selected_city_id = request.GET.get('city')

    # Obtiene todas las ciudades ordenadas alfabéticamente para rellenar el desplegable <select> (プルダウン用（よう）に全都市（ぜんとし）を名前順（なまえじゅん）で取得（しゅとく）する)
    all_cities = City.objects.order_by('name')

    # Prepara la consulta base con precarga de lecturas para evitar consultas repetidas (余分（よぶん）なDB検索（けんさく）を減（へ）らすため関連（かんれん）履歴（りれき）を先読（さきよ）みする基本（きほん）クエリ)
    cities_qs = City.objects.prefetch_related('readings').order_by('name')

    # Variables para el historial y las series del gráfico (履歴（りれき）とグラフ用（よう）データ列（れつ）を入（い）れる変数（へんすう）)
    history_readings = []
    chart_labels = []
    chart_pm25 = []
    chart_aqi = []

    # Comprueba si el usuario envió un ID de ciudad no vacío (空（から）ではない都市（とし）IDが送（おく）られたか確認（かくにん）する)
    if selected_city_id:
        # Filtra el QuerySet para quedarse solo con la ciudad cuyo id coincide (idが一致（いっち）する都市（とし）だけにクエリを絞（しぼ）り込（こ）む)
        cities_qs = cities_qs.filter(id=selected_city_id)

        # Busca las últimas 20 lecturas de esa ciudad ordenadas de más nueva a más antigua (その都市（とし）の最新（さいしん）20件（けん）の測定履歴（そくていりれき）を新（あたら）しい順（じゅん）に取得（しゅとく）する)
        history_readings = list(
            AirQualityReading.objects.filter(city_id=selected_city_id)
            .order_by('-recorded_at')[:20]
        )

        # Invierte una copia para que el gráfico avance cronológicamente de izquierda a derecha (グラフが左（ひだり）から右（みぎ）へ時系列（じけいれつ）で進（すす）むよう逆順（ぎゃくじゅん）コピーを作（つく）る)
        chronological_readings = list(reversed(history_readings))

        # Recorre las lecturas en orden cronológico para armar etiquetas y valores (時系列順（じけいれつじゅん）に測定値（そくていち）を回（まわ）し、ラベルと値（あたい）を作（つく）る)
        for reading in chronological_readings:
            # Formatea la fecha y hora local de forma legible para el eje X (X軸（じく）で見（み）やすいよう日時（にちじ）を文字列（もじれつ）に整形（せいけい）する)
            chart_labels.append(reading.recorded_at.strftime('%Y-%m-%d %H:%M'))
            # Añade PM2.5 (o None si falta el dato para dejar hueco en la línea) (PM2.5を追加（ついか）する。欠損（けっそん）ならNoneにして線（せん）を途切（とぎ）れさせる)
            chart_pm25.append(reading.pm25)
            # Añade el AQI europeo (o None si falta el dato) (欧州（おうしゅう）AQIを追加（ついか）する。欠損（けっそん）ならNoneにする)
            chart_aqi.append(reading.aqi)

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

    # Empaqueta todos los datos, serializando las listas del gráfico a JSON (グラフ用（よう）リストをJSON化（か）しつつ、全（すべ）ての変数をまとめる)
    context = {
        'all_cities': all_cities,
        'selected_city_id': str(selected_city_id) if selected_city_id else '',
        'city_rows': city_rows,
        'history_readings': history_readings,
        'chart_labels_json': json.dumps(chart_labels),
        'chart_pm25_json': json.dumps(chart_pm25),
        'chart_aqi_json': json.dumps(chart_aqi),
    }

    # Renderiza home.html con los datos del contexto y devuelve la respuesta (コンテキストを使（つか）ってhome.htmlを描画（びょうが）し、レスポンスを返（かえ）す)
    return render(request, 'air_quality/home.html', context)

def api_latest_readings(request):
    city_id = request.GET.get('city')
    cities_qs = City.objects.prefetch_related('readings').order_by('name')

    if city_id:
        cities_qs = cities_qs.filter(id=city_id)

    results = []