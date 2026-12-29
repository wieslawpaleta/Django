# "from django.urls import path" importa la función de Django para definir rutas URL (URLルーティング用（よう）の関数（かんすう）を読み込（よみこ）む)
from django.urls import path

# "from . import views" importa nuestro archivo views.py de la aplicación actual (現在（げんざい）のアプリからviews.pyモジュールを読み込（よみこ）む)
from . import views

# "urlpatterns" es la lista de rutas que pertenecen a la aplicación air_quality (air_qualityアプリに属（ぞく）するURLパターンの一覧（いちらん）)
urlpatterns = [
    # "path('', views.home, name='home')" conecta la URL raíz de la app con la vista home (アプリのルートURLをhomeビューに割（わ）り当（あ）てる)
    path('', views.home, name='home'),
]
