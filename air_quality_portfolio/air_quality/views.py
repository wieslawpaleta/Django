# "from django.shortcuts import render" importa la función de Django que mezcla datos de Python con una plantilla HTML (DjangoのHTMLテンプレートにPythonのデータを混（ま）ぜて描画（びょうが）する便利関数（べんりかんすう）を読み込（よみこ）む)
from django.shortcuts import render

# "from .models import City" importa nuestra tabla City desde models.py en esta misma aplicación (同（おな）じアプリ内のmodels.pyからCityテーブルを読み込（よみこ）む)
from .models import AirQualityReading ,City


# "def home(request):" define una función vista que recibe una petición del navegador y devuelve una página web (ブラウザからのリクエストを受（う）け取（と）り、Webページを返（かえ）すビュー関数（かんすう）を定義（ていぎ）する)
def home(request):
    # "City.objects.prefetch_related('readings')" carga todas las ciudades y precarga sus lecturas para evitar consultas extra lentas (全都市（ぜんとし）と関連（かんれん）する測定値（そくていち）をまとめて先読（さきよ）みし、余分（よぶん）なDB検索（けんさく）を減（へ）らす)
    cities = City.objects.prefetch_related('readings').order_by('name')

    # Crea una lista vacía para guardar un diccionario por ciudad con su lectura más reciente (都市（とし）ごとの辞書（じしょ）リストを作（つく）り、最新（さいしん）の測定値（そくていち）を含（ふく）める)
    city_rows = []

    # Recorre uno por uno cada objeto City obtenido de la base de datos (データベースから取得（しゅとく）した全（すべ）てのCityオブジェクトを順番（じゅんばん）に処理（しょり）する)
    for city in cities:
        # "city.readings.order_by('-recorded_at').first()" coge la lectura más nueva ordenando por fecha descendente, o None si no hay (日時（にちじ）の降順（こうじゅん）で最新（さいしん）の測定値（そくていち）を取（と）る。なければNone)
        latest_reading = city.readings.order_by('-recorded_at').first()

        # Añade un diccionario con la ciudad y su última lectura a nuestra lista (都市（とし）と最新（さいしん）の測定値（そくていち）をまとめた辞書（じしょ）をリストに追加（ついか）する)
        city_rows.append({
            'city': city,
            'latest': latest_reading,
        })

    # "context" es el diccionario de variables que enviamos a la plantilla HTML (HTMLテンプレートへ渡（わた）す変数（へんすう）の辞書（じしょ）)
    context = {
        'city_rows': city_rows,
    }

    # "render(request, ...)" construye la respuesta HTML final usando nuestra plantilla y el contexto (テンプレートとコンテキストを使（つか）って最終的（さいしゅうてき）なHTMLレスポンスを作（つく）る)
    return render(request, 'air_quality/home.html', context)
