"""
可視化ヘルパー関数

Earth Engine データを Jupyter Notebook で可視化するための
ユーティリティ関数を提供します。
"""

import ee
import folium
import geemap


def create_map(center: list = [35.6762, 139.6503], zoom: int = 10) -> geemap.Map:
    """
    インタラクティブな地図を作成します。

    Args:
        center: 地図の中心座標 [緯度, 経度]
        zoom: 初期ズームレベル

    Returns:
        geemap.Map オブジェクト
    """
    Map = geemap.Map(center=center, zoom=zoom, ee_initialize=False)
    return Map


def add_change_layer(Map: geemap.Map, change_image: ee.Image,
                    name: str = "Change Magnitude",
                    min_val: float = 0.0, max_val: float = 0.5) -> None:
    """
    変化マップレイヤーを地図に追加します。

    Args:
        Map: geemap.Map オブジェクト
        change_image: 変化の大きさを表す画像
        name: レイヤー名
        min_val: 最小値
        max_val: 最大値
    """
    vis_params = {
        'min': min_val,
        'max': max_val,
        'palette': ['blue', 'cyan', 'yellow', 'orange', 'red']
    }
    Map.addLayer(change_image, vis_params, name)


def add_similarity_layer(Map: geemap.Map, similarity_image: ee.Image,
                        name: str = "Similarity Map",
                        min_val: float = 0.7, max_val: float = 1.0) -> None:
    """
    類似度マップレイヤーを地図に追加します。

    Args:
        Map: geemap.Map オブジェクト
        similarity_image: 類似度を表す画像
        name: レイヤー名
        min_val: 最小値
        max_val: 最大値
    """
    vis_params = {
        'min': min_val,
        'max': max_val,
        'palette': ['white', 'yellow', 'orange', 'red']
    }
    Map.addLayer(similarity_image, vis_params, name)


def add_hotspot_layer(Map: geemap.Map, hotspots: ee.FeatureCollection,
                     name: str = "Change Hotspots",
                     color: str = 'red') -> None:
    """
    ホットスポットポリゴンレイヤーを地図に追加します。

    Args:
        Map: geemap.Map オブジェクト
        hotspots: ホットスポットのFeatureCollection
        name: レイヤー名
        color: ポリゴンの色
    """
    Map.addLayer(hotspots, {'color': color}, name)


def add_reference_point(Map: geemap.Map, point: ee.Geometry.Point,
                       name: str = "Reference Point") -> None:
    """
    参照地点を地図に追加します。

    Args:
        Map: geemap.Map オブジェクト
        point: 参照地点
        name: レイヤー名
    """
    Map.addLayer(point, {'color': 'blue'}, name)


def create_split_map(left_layer: ee.Image, right_layer: ee.Image,
                    left_label: str = "Year 1", right_label: str = "Year 2",
                    vis_params: dict = None) -> geemap.Map:
    """
    2つの画像を左右に分割表示する地図を作成します。

    Args:
        left_layer: 左側に表示する画像
        right_layer: 右側に表示する画像
        left_label: 左側のラベル
        right_label: 右側のラベル
        vis_params: 可視化パラメータ

    Returns:
        分割表示の地図
    """
    if vis_params is None:
        vis_params = {
            'min': 0,
            'max': 0.5,
            'palette': ['blue', 'cyan', 'yellow', 'orange', 'red']
        }

    Map = geemap.Map(ee_initialize=False)
    Map.split_map(
        left_layer=left_layer,
        right_layer=right_layer,
        left_label=left_label,
        right_label=right_label,
        left_args=vis_params,
        right_args=vis_params
    )
    return Map


def display_feature_info(feature: ee.Feature) -> dict:
    """
    フィーチャーの情報を表示します。

    Args:
        feature: Earth Engine Feature

    Returns:
        フィーチャーのプロパティ辞書
    """
    info = feature.getInfo()
    properties = info.get('properties', {})
    return properties


def create_legend(Map: geemap.Map, title: str, labels: list, colors: list) -> None:
    """
    地図に凡例を追加します。

    Args:
        Map: geemap.Map オブジェクト
        title: 凡例のタイトル
        labels: ラベルのリスト
        colors: 色のリスト
    """
    legend_dict = dict(zip(labels, colors))
    Map.add_legend(title=title, legend_dict=legend_dict)


def export_to_drive(image: ee.Image, description: str, folder: str = "GEE_Exports",
                   region: ee.Geometry = None, scale: int = 10) -> ee.batch.Task:
    """
    画像を Google Drive にエクスポートします。

    Args:
        image: エクスポートする画像
        description: エクスポートタスクの説明
        folder: Drive のフォルダ名
        region: エクスポート範囲
        scale: エクスポートスケール（メートル）

    Returns:
        エクスポートタスク
    """
    task = ee.batch.Export.image.toDrive(
        image=image,
        description=description,
        folder=folder,
        region=region,
        scale=scale,
        maxPixels=1e13
    )
    task.start()
    print(f"Export task started: {description}")
    return task


def get_color_palette(palette_name: str = "change") -> list:
    """
    定義済みのカラーパレットを取得します。

    Args:
        palette_name: パレット名 ("change", "similarity", "hotspot")

    Returns:
        色のリスト
    """
    palettes = {
        'change': ['blue', 'cyan', 'yellow', 'orange', 'red'],
        'similarity': ['white', 'yellow', 'orange', 'red'],
        'hotspot': ['darkred', 'red', 'orange'],
        'terrain': ['green', 'yellow', 'brown', 'white']
    }
    return palettes.get(palette_name, palettes['change'])
