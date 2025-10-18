"""
Google Earth Engine ユーティリティ関数

AlphaEarth Foundations データセットを使用した分析のための
共通関数を提供します。
"""

import ee
import google.auth


def initialize_earth_engine(project_id: str) -> None:
    """
    Google Earth Engine を初期化します。

    Args:
        project_id: GCP プロジェクト ID

    Raises:
        Exception: 初期化に失敗した場合
    """
    try:
        credentials, _ = google.auth.default(scopes=[
            'https://www.googleapis.com/auth/cloud-platform',
            'https://www.googleapis.com/auth/earthengine'
        ])
        ee.Initialize(credentials=credentials, project=project_id)
        print(f"✓ Earth Engine initialized successfully with project: {project_id}")
    except Exception as e:
        raise Exception(f"Failed to initialize Earth Engine: {str(e)}")


def load_aef_image(year: int, geometry: ee.Geometry = None) -> ee.Image:
    """
    指定された年の AlphaEarth Foundations 画像を読み込みます。

    Args:
        year: 対象年（2017-2024）
        geometry: フィルタリング用のジオメトリ（オプション）

    Returns:
        64バンドの AEF 画像
    """
    collection = ee.ImageCollection('GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL')

    # 年でフィルタリング
    collection = collection.filterDate(f'{year}-01-01', f'{year}-12-31')

    # ジオメトリでフィルタリング（指定されている場合）
    if geometry is not None:
        collection = collection.filterBounds(geometry)

    # モザイク処理して単一画像に
    return collection.mosaic()


def compute_dot_product(image1: ee.Image, image2: ee.Image) -> ee.Image:
    """
    2つの画像間のドット積を計算します。

    64次元の埋め込みベクトル間の類似度を計算します。
    値が1.0に近いほど類似性が高く、変化が少ないことを示します。

    Args:
        image1: 1つ目の64バンド画像
        image2: 2つ目の64バンド画像

    Returns:
        ドット積を表す単一バンド画像
    """
    return image1.multiply(image2).reduce(ee.Reducer.sum())


def compute_change_magnitude(image1: ee.Image, image2: ee.Image) -> ee.Image:
    """
    2つの画像間の変化の大きさを計算します。

    変化の大きさは 1 - dot_product として定義されます。
    値が大きいほど変化が大きいことを示します。

    Args:
        image1: 1つ目の64バンド画像（通常は古い年）
        image2: 2つ目の64バンド画像（通常は新しい年）

    Returns:
        変化の大きさを表す単一バンド画像
    """
    dot_product = compute_dot_product(image1, image2)
    return ee.Image(1).subtract(dot_product)


def extract_embedding_vector(image: ee.Image, point: ee.Geometry.Point, scale: int = 10) -> ee.Dictionary:
    """
    指定された地点の埋め込みベクトルを抽出します。

    Args:
        image: 64バンドの AEF 画像
        point: サンプリング地点
        scale: サンプリングスケール（メートル）

    Returns:
        64次元の埋め込みベクトルを含む辞書
    """
    sample = image.sample(
        region=point,
        scale=scale,
        geometries=True
    ).first()

    return sample.toDictionary()


def create_similarity_map(reference_image: ee.Image, reference_point: ee.Geometry.Point,
                         search_image: ee.Image, scale: int = 10) -> ee.Image:
    """
    参照地点との類似度マップを作成します。

    Args:
        reference_image: 参照地点の埋め込みを含む画像
        reference_point: 参照地点
        search_image: 検索対象の画像
        scale: サンプリングスケール（メートル）

    Returns:
        類似度マップ（値が1.0に近いほど類似）
    """
    # 参照地点のベクトルを抽出
    reference_vector = reference_image.sample(
        region=reference_point,
        scale=scale,
        geometries=False
    ).first()

    # 各バンドの値を取得して画像として再構成
    band_names = reference_image.bandNames()

    def create_constant_band(band_name):
        band_value = reference_vector.getNumber(band_name)
        return ee.Image.constant(band_value).rename([band_name])

    reference_vector_image = ee.ImageCollection(
        band_names.map(create_constant_band)
    ).toBands().rename(band_names)

    # ドット積で類似度を計算
    return compute_dot_product(search_image, reference_vector_image)


def detect_change_hotspots(change_map: ee.Image, threshold: float,
                          geometry: ee.Geometry, scale: int = 10) -> ee.FeatureCollection:
    """
    変化のホットスポット（閾値を超える領域）を検出します。

    Args:
        change_map: 変化の大きさを表す画像
        threshold: 閾値（この値を超える領域を検出）
        geometry: 検索範囲
        scale: 処理スケール（メートル）

    Returns:
        検出されたホットスポットのポリゴン
    """
    # 閾値を適用してバイナリマスクを作成
    hotspots = change_map.gt(threshold)

    # ラスターをベクターに変換
    vectors = hotspots.reduceToVectors(
        geometry=geometry,
        scale=scale,
        geometryType='polygon',
        eightConnected=False,
        labelProperty='hotspot',
        maxPixels=1e8
    )

    return vectors


def get_visualization_url(image: ee.Image, vis_params: dict, name: str = "layer") -> str:
    """
    画像の可視化用タイル URL を取得します。

    Args:
        image: 可視化する画像
        vis_params: 可視化パラメータ（min, max, palette など）
        name: レイヤー名

    Returns:
        タイル URL
    """
    map_id = image.getMapId(vis_params)
    return map_id['tile_fetcher'].url_format
