

# **AlphaEarth Foundationsを活用したフルスタック地理空間情報アプリケーションの設計と実装**

## **第1部: 基礎概念とシステム設計**

本レポートの最初の部分では、具体的な実装方法（「どのように」）に入る前に、その背景となる「何を」「なぜ」を解説します。AlphaEarth Foundationsの核心を解き明かし、堅牢でスケーラブルなシステムアーキテクチャを確立します。そして、しばしば誤解されがちな認証・認可レイヤーに特に焦点を当て、必要なクラウド環境を構築するための明確で実践的なガイドを提供します。

### **1.1. AlphaEarth埋め込み入門: 新しい地理空間情報のプリミティブ**

#### **中核概念**

AlphaEarth Foundations (AEF) は、GOOGLE/SATELLITE\_EMBEDDING/V1/ANNUALというデータセットを生成します。これは視覚的な画像ではなく、地球の陸地と沿岸水のすべての10メートルピクセルに対して、高密度な64次元の数値表現（「埋め込み」）を年次で提供するものです 1。このデータセットは2017年から2024年まで利用可能です 3。

#### **抽象化の力**

これらの64個の数値（A00からA63のバンド）は、1年分のマルチセンサーデータ（光学、レーダー、LiDAR、気候モデルなど）を単一の分析可能なベクトルに圧縮した、学習済みの抽象概念です 1。Google DeepMindによるこの事前処理により、エンドユーザーは複雑なデータフュージョン、雲マスキング、大気補正などを行う必要がなくなり、高度な分析への参入障壁が劇的に低減します 7。

#### **統一原理: ベクトル類似度**

ユーザーが要求した3つのユースケースすべてを実現する中心的なメカニズムは、ベクトル類似度という数学的な概念であり、これは\*\*ドット積（内積）\*\*によって最も効率的に計算されます。AEFの埋め込みベクトルは単位長ベクトル（長さが1のベクトル）であるため、2つのベクトル（例えば、同じピクセルの異なる2つの年）間のドット積は、それらのベクトル間の角度のコサインに直接対応します。値が1.0に近いほどベクトルはほぼ同一（高い類似性、低い変化）であり、値が低いほど乖離（低い類似性、高い変化）していることを意味します 1。この単純な計算が、変化検出、類似性検索、クラスタリングといった機能を実現する鍵となります 8。

AEFの登場は、地理空間分析における根本的なパラダイムシフトを意味します。従来、アナリストは「特徴量エンジニアリング」に多くの時間を費やしてきました。これは、NDVIのような指数を手動で作成し、特定の衛星バンドを選択し、生のピクセルから意味を抽出するための複雑なアルゴリズムを記述する作業です 11。AEFはこれを「特徴量クエリ」へと転換させます。「特徴量」はすでに64次元の埋め込み空間にエンコードされており、アナリストのタスクは、この事前計算された意味空間に対して適切な質問（クエリ）を組み立てることになります。例えば、従来はマングローブ林を特定するために専用のモデルを構築する必要がありましたが 5、AEFを使えば、既知のマングローブピクセルの埋め込みベクトルを抽出し、データセット全体から類似したベクトルを持つピクセルを検索するだけで済みます。これにより、Googleが一度だけ計算負荷の高いモデル学習を行い、ユーザーはドット積のような単純で効率的なベクトル演算で強力な分析を実行できるため、分析が民主化されます 7。

### **1.2. フルスタックアプリケーションの設計図: スケーラブルなアーキテクチャ**

#### **アーキテクチャ概要**

高レベルのシステム図として、以下の3層アーキテクチャを提案します。

1. **フロントエンド (React/Mapbox GL JS):** ユーザーインターフェース。ユーザー入力（ポリゴンの描画、年の選択など）を受け取り、地図データをレンダリングします。重い計算はすべてオフロードする「シンクライアント」として機能します。  
2. **バックエンド (Python/FastAPI):** 安全な中間サービス。その役割は、(a) フロントエンドにシンプルなREST APIを公開し、(b) GEEの認証情報を安全に管理し、(c) フロントエンドからのリクエストをGEE API呼び出しに変換し、(d) GEEの結果（タイルURL、GeoJSON）をクライアント用にフォーマットすることです。  
3. **地理空間計算レイヤー (Google Earth Engine):** すべてのペタバイト規模のデータ処理が行われる強力な基盤です。

#### **分離の論理的根拠**

この分離されたアーキテクチャはベストプラクティスです。クライアント側でのサービスアカウントキーの漏洩を防ぐ重要なセキュリティ境界を強制し 12、各コンポーネントが独立してスケールすることを可能にします。バックエンドはGEEとの通信に最適化され、フロントエンドは応答性の高いユーザーエクスペリエンスの提供に集中できます。

### **1.3. 環境設定: GCPからGEEへ**

#### **前提条件の検証**

このセクションでは、ユーザーの不確実性に直接対処するための確定的なチェックリストを提供します。

* **ステップ1: GCPプロジェクト:** Google Cloudプロジェクトは、すべてのリソース、課金、権限の基礎となるコンテナです 13。  
* **ステップ2: APIの有効化:** **Google Earth Engine API**が有効になっていることを確認します。さらに重要な点として、GEEクライアントライブラリが正しく機能し、クォータを管理するために必要な**Service Usage API** (serviceusage.googleapis.com) も有効にする必要があります 14。  
* **ステップ3: GEEへの登録:** GCPプロジェクトは、商用または非商用利用のためにEarth Engineに登録されている必要があります 13。これは単にAPIを有効にするのとは別のステップであり、よくある失敗の原因です。

#### **認証プロトコル: バックエンド操作のためのサービスアカウント**

バックエンドアプリケーションが自動化された非対話的なタスクを実行する場合、サービスアカウントは業界標準の認証方法です 15。これはアプリケーションに永続的な非人間的なアイデンティティを提供し、本番環境には不可欠です 16。GCPコンソールでサービスアカウントを作成し、JSONキーファイルを生成し、このファイルを安全に管理（環境変数やシークレットマネージャーの使用など）する手順を説明します。このキーファイルは、**決してバージョン管理にコミットしてはなりません** 16。

#### **Identity and Access Management (IAM): 真のゲートキーパー**

サービスアカウントには、そのタスクを実行するために必要な最小限の権限のみを付与すべきであるという「最小権限の原則」を導入します 17。以下の表は、権限を設定するための明確で実践的なガイドです。

**表1: GEEアプリケーション開発に不可欠なIAMロール**

| ロールID | タイトル | 説明 | プリンシパル | 目的と正当性 |
| :---- | :---- | :---- | :---- | :---- |
| roles/earthengine.writer | Earth Engineリソース書き込み | アセットの読み取りと、エクスポートタスクの作成を含む計算の実行権限を付与します 14。 | サービスアカウント | **中核的な運用ロール:** バックエンドがアプリケーションに代わって必要なすべてのAEFクエリと分析を実行できるようにします。Viewerロールでは計算（earthengine.computations.create）が許可されないため不十分です 18。 |
| roles/serviceusage.serviceUsageConsumer | Service Usageコンシューマー | 有効化されたサービスの利用とクォータの一覧表示を許可します 14。 | サービスアカウント | **重要な前提条件:** GEEクライアントライブラリ（ee.Initialize()）は、プロジェクトがGEEサービスを利用できることを確認する必要があるため、このロールがないと失敗します。これは微妙ですが極めて重要な依存関係です。 |
| roles/iam.serviceAccountUser | サービスアカウントユーザー | プリンシパルがサービスアカウントとして操作を実行できるようにします。 | 開発者（ユーザーアカウント） | **開発とデバッグ:** ローカルでバックエンドを開発する際に、開発者のgcloud認証情報がサービスアカウントを借用できるようにし、ローカルでの開発ループを簡素化します。 |
| roles/editor または roles/owner | 編集者 / オーナー | GCPプロジェクト全体にわたる広範な権限。 | 開発者（ユーザーアカウント） | **初期設定のみ:** APIの有効化やサービスアカウントの作成など、プロジェクトの初期設定タスクに必要です 14。日常的な開発では、より粒度の細かいロールに置き換えるべきです。 |

GEEの初期化が成功するかどうかは、単一のチェックではなく、依存関係の連鎖によって決まります。ee.Initialize()の呼び出しは、GEEクライアントライブラリ、Service Usage API、IAMポリシー、そしてGEE APIへと連なります。この連鎖のどこかで失敗すると、一般的な認証エラーが発生し、デバッグが困難になります。特にserviceusage.serviceUsageConsumerロールは、この連鎖の中で最も見落とされがちな要素です。GEEクライアントライブラリは、GEEサービスに接続を試みる前に、まずService Usage APIに問い合わせ、指定されたプロジェクトがGEE APIを**利用する許可**を持っているかを確認します。この確認にはserviceusage.services.use権限が必要であり、これがなければGEE固有の権限が評価される前に初期化が失敗します 14。したがって、表1のように、この自明ではないロールを含むチェックリストを提供することが、開発者の負担を軽減するために不可欠です。

---

## **第2部: バックエンド実装 (PythonとFastAPI)**

このセクションでは、バックエンドサービスの完全な設計図を提供します。パフォーマンスと使いやすさからPythonとFastAPIフレームワークを使用しますが、その原則はTypeScript/Node.js環境にも直接応用可能です。

### **2.1. プロジェクト設定とGEEクライアントの初期化**

Pythonの仮想環境を設定し、必要なライブラリ（google-auth, earthengine-api, fastapi, uvicorn）をインストールします。また、Google Cloudライブラリ認証の標準的な方法である、GOOGLE\_APPLICATION\_CREDENTIALS環境変数をサービスアカウントのJSONキーファイルを指すように設定する方法もカバーします 16。

サーバー起動時に一度だけ実行される、サービスアカウント認証情報を使用してEarth Engineライブラリを初期化する再利用可能なPythonスニペットを提供します。

Python

import ee  
import google.auth

\# サービスアカウント認証情報を使用して認証  
\# これは自動的にGOOGLE\_APPLICATION\_CREDENTIALS環境変数を使用します  
credentials, project\_id \= google.auth.default(scopes=\[  
    'https://www.googleapis.com/auth/cloud-platform',  
    'https://www.googleapis.com/auth/earthengine'  
\])

\# GCPプロジェクトIDを明示的に指定して初期化  
ee.Initialize(credentials=credentials, project='your-gcp-project-id')

このコードは、古いee.ServiceAccountCredentialsメソッドではなく、google.authを使用した現代的で推奨されるアプローチを示しています 20。

### **2.2. APIコントラクトの設計**

Reactフロントエンドが利用する、明確でリソース指向のAPIを定義します。すべての地理空間パラメータ（点、ポリゴン）は、標準的なGeoJSON形式で受け取ることを想定します。以下の表は、フロントエンドとバックエンド間の正式な契約として機能します。

**表2: バックエンドAPIエンドポイント定義**

| エンドポイント | メソッド | 説明 | リクエストペイロード (JSON Body) | 成功レスポンス (JSON) |
| :---- | :---- | :---- | :---- | :---- |
| /v1/analysis/temporal-change | POST | 指定された地点とバッファ半径について、2つの年間の変化マップを計算します。 | { "geojson": GeoJSON Point, "year1": int, "year2": int, "buffer\_m": int } | { "tileUrl": "https://earthengine.googleapis.com/..." } |
| /v1/analysis/change-hotspots | POST | ユーザーが定義したポリゴン内で変化の大きい領域を特定します。 | { "geojson": GeoJSON Polygon, "year1": int, "year2": int, "threshold": float } | { "results": GeoJSON FeatureCollection } |
| /v1/analysis/similarity-search | POST | 指定されたバウンディングボックス内で、参照地点に類似した場所を検索します。 | { "ref\_geojson": GeoJSON Point, "bbox\_geojson": GeoJSON Polygon, "year": int, "threshold": float } | { "tileUrl": "https://earthengine.googleapis.com/..." } |

### **2.3. GEEにおける中核的な計算ロジック**

GOOGLE/SATELLITE\_EMBEDDING/V1/ANNUAL ImageCollectionを年とジオメトリでフィルタリングし、結果をモザイク処理して分析用の単一の64バンド画像にするヘルパー関数を提供します 22。

2つの64バンドGEE Imageオブジェクト（異なる2つの年を表す）を受け取り、image1.multiply(image2).reduce(ee.Reducer.sum())を使用してピクセルごとにドット積を計算する中心的なPython関数を作成します。この1行のコードが、変化検出ロジックの計算コアです 1。

「ホットスポット」のユースケースでは、変化マップに閾値を適用し（change\_map.gt(threshold)）、変化の大きい領域のバイナリマスクを作成します。次にimage.reduceToVectors()を使用して、これらのラスターピクセルをフロントエンドに送信できるベクターポリゴン（GeoJSONフィーチャ）に変換する方法を示します 9。

### **2.4. フロントエンドへの可視化データの提供**

#### **getMapIdによるラスタータイル**

年次変化や類似性検索のユースケースでは、出力は連続的なラスターマップです。これを表示する最も効率的な方法は、動的なマップタイルを生成することです。ee\_image.getMapId(vis\_params)を呼び出すPythonコードを示します。これはtile\_urlとmapidを返し、このURLテンプレートがフロントエンドに送信され、Mapboxが利用します 24。

#### **GeoJSONによるベクターデータ**

「ホットスポット」のユースケースでは、結果はポリゴンのセットです。バックエンドはGEEの計算を実行し、.getInfo()を使用して結果をGeoJSON FeatureCollectionとして取得し、これをクライアントへのJSONレスポンスとしてシリアライズします 26。大規模な結果セットに対して.getInfo()を使用する際の制限とパフォーマンスへの影響についての重要な注意点を加えます。

---

## **第3部: フロントエンド実装 (ReactとMapbox GL JS)**

このセクションでは、直感的なユーザーインターフェースを作成し、バックエンドから提供される地理空間データを効率的にレンダリングすることに焦点を当て、クライアントサイドアプリケーションの構築を詳述します。

### **3.1. プロジェクト設定と地図の統合**

TypeScriptテンプレートを使用してcreate-react-appでプロジェクトを立ち上げます。地図ライブラリとしてMapbox GL JSを統合し、React環境での地図の状態管理を簡素化するモダンなフックベースのラッパーであるreact-map-glライブラリを推奨します 28。ビューポートの状態（緯度、経度、ズーム）の管理を含む、フルスクリーンマップコンポーネントの基本的なセットアップを示します。

### **3.2. UIコンポーネントと状態管理**

主要なReactコンポーネントの作成概要を説明します。

* 年を選択するためのスライダーやドロップダウンを持つControlPanelコンポーネント。  
* 3つの異なる分析タイプをトリガーするボタン。  
* 「ホットスポット」分析のためにユーザーがポリゴンを描画できるようにする描画ツール（例: mapbox-gl-draw）の統合。

ReactのuseStateとuseCallbackフックを使用して、ユーザーの選択、ローディング状態、APIレスポンス（タイルURL、GeoJSONデータなど）を管理します。これにより、UIの応答性を保ち、GEEの計算中にユーザーにフィードバックを提供します。

### **3.3. バックエンドAPIとの通信**

fetch APIやaxiosのようなライブラリを使用して、表2で定義されたバックエンドエンドポイントにPOSTリクエストを行うTypeScriptの例を提供します。これには、GeoJSONジオメトリやその他のパラメータでリクエストボディを正しくフォーマットすることが含まれます。また、ネットワークの問題やGEEの計算が失敗した場合にバックエンドから返されるエラーを管理するための堅牢なエラーハンドリングを実装します。

### **3.4. 地図上へのGEEデータのレンダリング**

#### **ラスタータイルレイヤー**

動的なGEEレイヤーを追加するための主要なreact-map-glのパターンを示します。フロントエンドがバックエンドからtileUrlを受け取ると、新しいSourceとLayerを地図に追加します。Sourceのタイプは'raster'で、そのtilesプロパティはGEEタイルサーバーのURLを含むURL配列に設定されます 30。

#### **ベクターGeoJSONレイヤー**

フロントエンドが「ホットスポット」エンドポイントからGeoJSONオブジェクトを受け取ると、タイプ'geojson'のSourceを追加し、そのデータをdataプロパティに設定します。対応するタイプ'fill'または'line'のLayerを使用して、検出されたホットスポットポリゴンを地図上でスタイル付けして表示します 29。

アプリケーションの応答性は、すべてのGEE計算をバックエンドに担当させるというアーキテクチャ上の決定に直接結びついています。フロントエンドは、遅くて安全でないGEEとの直接通信を決して行いません。代わりに、専用のバックエンドに軽量なHTTPリクエストを迅速に行い、バックエンドは単純なタイルURLか事前計算されたGeoJSONを返します。GEEの計算は数秒から数分かかることがありますが、このバックエンドプロキシのパターンにより、フロントエンドはリクエストを送信後すぐにローディングスピナーを表示できます。バックエンドが非同期で長時間実行されるGEEタスクを処理し、完了すると非常に小さなペイロード（URL文字列や適度なサイズのGeoJSON）を返します。Mapbox GL JSはタイルレイヤーとGeoJSONのレンダリングに高度に最適化されているため、クライアントでの描画はほぼ瞬時に行われます。このアーキテクチャは、遅い計算（サーバーサイド）と速いレンダリング（クライアントサイド）を効果的に分離し、UIが常に滑らかで応答性を保つことを保証します。

---

## **第4部: ユースケース別の詳細な実装**

この統合セクションでは、バックエンドとフロントエンドのコンポーネントを組み合わせて、要求された3つの機能を構築し、コードスニペットとステップバイステップのロジックを提供します。

### **4.1. ユースケース1: 年次変化の可視化**

* **フロントエンドフロー:** ユーザーが地図上の地点を選択し、スライダーでyear1とyear2を選択。「比較」ボタンをクリックします。  
* **APIコール:** フロントエンドは、地点のGeoJSONと2つの年を添えて/v1/analysis/temporal-changeにPOSTリクエストを送信します。  
* **バックエンドロジック:** バックエンドは両年のAEF画像を取得し、ドット積を計算します。次に、1 \- dotProductとして「変化の大きさ」マップを作成し、可視化パラメータ（例: 低変化から高変化への青から赤へのカラーパレット）を定義し、getMapIdを呼び出してタイルURLを返します。  
* **フロントエンドレンダリング:** ReactアプリはタイルURLを受け取り、変化をヒートマップとして可視化する新しいラスターレイヤーを地図に追加します。

### **4.2. ユースケース2: 高変化ホットスポットの検出**

* **フロントエンドフロー:** ユーザーが「ポリゴン描画」ツールを選択し、関心領域を描画。2つの年を選択し、「ホットスポットを検索」をクリックします。  
* **APIコール:** フロントエンドは、ポリゴンのGeoJSON、年、そして変化の閾値（例: 0.15、これはドット積が0.85未満を意味する）を添えて/v1/analysis/change-hotspotsにPOSTリクエストを送信します。  
* **バックエンドロジック:** バックエンドは以前と同様に変化マップを計算します。次に.gt(threshold)を適用してバイナリマスクを作成し、.reduceToVectors()で結果をベクター化し、.getInfo()を呼び出してGeoJSONを取得して返します。  
* **フロントエンドレンダリング:** ReactアプリはGeoJSON FeatureCollectionを受け取り、検出されたホットスポットポリゴンを半透明の赤色で強調表示する新しいベクターレイヤーを追加します。

### **4.3. ユースケース3: 類似地点の検索（セマンティック検索）**

* **フロントエンドフロー:** ユーザーが地図上の参照地点（例: 既知の太陽光発電所）をクリックし、年を選択して「類似を検索」をクリックします。  
* **APIコール:** フロントエンドは、参照地点のGeoJSONと現在の地図のバウンディングボックスを検索エリアとして/v1/analysis/similarity-searchにPOSTリクエストを送信します。  
* **バックエンドロジック:**  
  1. 指定された年のAEF画像を読み込みます。  
  2. 参照地点の正確な位置で64バンドの埋め込みベクトルをサンプリングします（image.sample(point, scale)）。これが「ターゲット」ベクトルとなります 9。  
  3. 画像全体とこの単一のターゲットベクトルとのドット積を計算します。これにより、ピクセル値が1に近いほど参照地点に非常に類似していることを示す類似性マップが生成されます。  
  4. 高い類似性を持つ領域を強調表示する可視化パラメータを定義し、getMapIdを呼び出してタイルURLを生成します。  
* **フロントエンドレンダリング:** アプリは類似性マップを新しいラスターレイヤーとして表示し、ユーザーが選択した地点と類似した地理空間的特性を共有する場所のヒートマップを効果的に示します 2。

---

## **第5部: 結論と今後の展望**

### **5.1. アーキテクチャパターンの要約**

GEEプラットフォーム上でアプリケーションを構築する際の、セキュリティ、スケーラビリティ、ユーザーエクスペリエンスの観点からの3層バックエンドプロキシアーキテクチャの利点を再確認します。また、AEFを用いた広範な高度地理空間AIタスクにおいて、単純で統一的な計算プリミティブとしてのドット積の力を改めて強調します。

### **5.2. 高度な応用と次のステップ**

* **BigQueryによる大規模ベクター分析:** 「ホットスポット」ユースケースでは.getInfo()に制限があります。バックエンドがGEEからベクター結果をGoogle Cloud Storageにエクスポートし、それをBigQueryにロードする高度なワークフローを提案します。BigQueryの地理空間関数を使用すれば、大規模な分析や、フロントエンドへのより効率的なデータ提供が可能になります 27。  
* **類似性検索を超えて: 教師あり分類:** 同じ埋め込みベクトルを特徴量として使用し、従来のメソッドよりも大幅に少ない訓練データで土地被覆分類のための機械学習モデル（例: ランダムフォレスト、SVM）を訓練する方法を簡潔に説明します 8。  
* **未来への備え:** より高解像度、あるいはリアルタイムの埋め込みモデルの可能性に言及し、本レポートで設計した柔軟なアーキテクチャが、Googleからのこのような将来の進歩を組み込むのに適していることを示します 5。

#### **引用文献**

1. Satellite Embedding V1 | Earth Engine Data Catalog | Google for Developers, 10月 13, 2025にアクセス、 [https://developers.google.com/earth-engine/datasets/catalog/GOOGLE\_SATELLITE\_EMBEDDING\_V1\_ANNUAL](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL)  
2. From Imagery to Insight: Google AlphaEarth Foundations in CARTO, 10月 13, 2025にアクセス、 [https://carto.com/blog/google-alphaearth-foundations-in-carto](https://carto.com/blog/google-alphaearth-foundations-in-carto)  
3. Google、地球観測AI「AlphaEarth」で仕掛ける壮大なプラットフォーム戦略 ― 2017-2024年データを完全無償公開の真意とは｜yutapii \- note, 10月 13, 2025にアクセス、 [https://note.com/yutapii/n/n2a70abf19ef7](https://note.com/yutapii/n/n2a70abf19ef7)  
4. AlphaEarth \- leafmap, 10月 13, 2025にアクセス、 [https://leafmap.org/maplibre/AlphaEarth/](https://leafmap.org/maplibre/AlphaEarth/)  
5. AlphaEarth: A Deep Dive Into Google's AI For Climate Action \- Binary Verse AI, 10月 13, 2025にアクセス、 [https://binaryverseai.com/alphaearth-guide/](https://binaryverseai.com/alphaearth-guide/)  
6. AlphaEarth Foundations helps map our planet in unprecedented ..., 10月 13, 2025にアクセス、 [https://deepmind.google/discover/blog/alphaearth-foundations-helps-map-our-planet-in-unprecedented-detail/](https://deepmind.google/discover/blog/alphaearth-foundations-helps-map-our-planet-in-unprecedented-detail/)  
7. Google's Self-Evolving AI Agents: Redefining Research, ML & Earth \- YouTube, 10月 13, 2025にアクセス、 [https://www.youtube.com/watch?v=0HhrdIPi6ik](https://www.youtube.com/watch?v=0HhrdIPi6ik)  
8. AI-powered pixels: Introducing Google's Satellite Embedding dataset \- Medium, 10月 13, 2025にアクセス、 [https://medium.com/google-earth/ai-powered-pixels-introducing-googles-satellite-embedding-dataset-31744c1f4650](https://medium.com/google-earth/ai-powered-pixels-introducing-googles-satellite-embedding-dataset-31744c1f4650)  
9. Similarity Search with Satellite Embedding Dataset | Google Earth Engine, 10月 13, 2025にアクセス、 [https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-05-similarity-search](https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-05-similarity-search)  
10. AlphaEarth Foundations and the Satellite Embedding dataset \- YouTube, 10月 13, 2025にアクセス、 [https://www.youtube.com/watch?v=1oiyyIloqxo](https://www.youtube.com/watch?v=1oiyyIloqxo)  
11. AlphaEarth by Google : r/gis \- Reddit, 10月 13, 2025にアクセス、 [https://www.reddit.com/r/gis/comments/1mu80nd/alphaearth\_by\_google/](https://www.reddit.com/r/gis/comments/1mu80nd/alphaearth_by_google/)  
12. Earth Engine API in Client-Side Web Apps \- Google for Developers, 10月 13, 2025にアクセス、 [https://developers.google.com/earth-engine/custom-apps/client-js](https://developers.google.com/earth-engine/custom-apps/client-js)  
13. Earth Engine access \- Google for Developers, 10月 13, 2025にアクセス、 [https://developers.google.com/earth-engine/guides/access](https://developers.google.com/earth-engine/guides/access)  
14. Control access to resources | Google Earth Engine | Google for ..., 10月 13, 2025にアクセス、 [https://developers.google.com/earth-engine/guides/access\_control](https://developers.google.com/earth-engine/guides/access_control)  
15. Authentication methods at Google, 10月 13, 2025にアクセス、 [https://cloud.google.com/docs/authentication](https://cloud.google.com/docs/authentication)  
16. Google Earth Engine Service Account \- Tethys Platform 4.3, 10月 13, 2025にアクセス、 [http://docs.tethysplatform.org/en/stable/tutorials/google\_earth\_engine/part\_3/service\_account.html](http://docs.tethysplatform.org/en/stable/tutorials/google_earth_engine/part_3/service_account.html)  
17. Compute Engine IAM roles and permissions \- Google Cloud, 10月 13, 2025にアクセス、 [https://cloud.google.com/compute/docs/access/iam](https://cloud.google.com/compute/docs/access/iam)  
18. Google Earth Engine roles and permissions | Identity and Access Management (IAM), 10月 13, 2025にアクセス、 [https://cloud.google.com/iam/docs/roles-permissions/earthengine](https://cloud.google.com/iam/docs/roles-permissions/earthengine)  
19. Install Google Earth Engine Python API, 10月 13, 2025にアクセス、 [https://courses.spatialthoughts.com/install-gee-python-api.html](https://courses.spatialthoughts.com/install-gee-python-api.html)  
20. Earth Engine \- Authentication and Initialization \- Google for Developers, 10月 13, 2025にアクセス、 [https://developers.google.com/earth-engine/guides/auth](https://developers.google.com/earth-engine/guides/auth)  
21. ee.Authenticate \- Earth Engine \- Google for Developers, 10月 13, 2025にアクセス、 [https://developers.google.com/earth-engine/apidocs/ee-authenticate](https://developers.google.com/earth-engine/apidocs/ee-authenticate)  
22. Improving Landscape Analysis and Agricultural Monitoring by Using Satellite Embedding Datasets. | by carlos carbajal | Aug, 2025 | Medium, 10月 13, 2025にアクセス、 [https://medium.com/@cmcarbajal/improving-landscape-analysis-and-agricultural-monitoring-by-using-satellite-embedding-datasets-2884fd3592fe](https://medium.com/@cmcarbajal/improving-landscape-analysis-and-agricultural-monitoring-by-using-satellite-embedding-datasets-2884fd3592fe)  
23. Introduction to the Satellite Embedding Dataset | Google Earth Engine, 10月 13, 2025にアクセス、 [https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-01-introduction](https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-01-introduction)  
24. Visualize Google Earth Engine Datasets \- Tethys Platform 4.3, 10月 13, 2025にアクセス、 [http://docs.tethysplatform.org/en/stable/tutorials/google\_earth\_engine/part\_1/vis\_gee\_layers.html](http://docs.tethysplatform.org/en/stable/tutorials/google_earth_engine/part_1/vis_gee_layers.html)  
25. Google earth \- leafmap, 10月 13, 2025にアクセス、 [https://leafmap.org/maplibre/google\_earth/](https://leafmap.org/maplibre/google_earth/)  
26. How to Convert ESRI Shapefiles (SHP) to GeoJSON and TopoJSON for Creating Map Visuals and Geospatial Analysis | Medium, 10月 13, 2025にアクセス、 [https://medium.com/@binyoh/how-to-convert-esri-shapefiles-shp-to-geojson-and-topojson-for-creating-map-visuals-and-8e11f7df82ca](https://medium.com/@binyoh/how-to-convert-esri-shapefiles-shp-to-geojson-and-topojson-for-creating-map-visuals-and-8e11f7df82ca)  
27. Working with geospatial data | BigQuery \- Google Cloud, 10月 13, 2025にアクセス、 [https://cloud.google.com/bigquery/docs/geospatial-data](https://cloud.google.com/bigquery/docs/geospatial-data)  
28. Geospatial Library \- EarthOnDrive, 10月 13, 2025にアクセス、 [https://www.earthondrive.com/index.php?route=information/information\&information\_id=31](https://www.earthondrive.com/index.php?route=information/information&information_id=31)  
29. Cloud-based GIS and web processing | Geospatial Engineering Class Notes \- Fiveable, 10月 13, 2025にアクセス、 [https://fiveable.me/geospatial-engineering/unit-9/cloud-based-gis-web-processing/study-guide/euZO3hZYJ9DtperE](https://fiveable.me/geospatial-engineering/unit-9/cloud-based-gis-web-processing/study-guide/euZO3hZYJ9DtperE)  
30. Newest 'mapbox' Questions \- Geographic Information Systems Stack Exchange, 10月 13, 2025にアクセス、 [https://gis.stackexchange.com/questions/tagged/mapbox](https://gis.stackexchange.com/questions/tagged/mapbox)  
31. Newest 'vector-tiles' Questions \- Stack Overflow, 10月 13, 2025にアクセス、 [https://stackoverflow.com/questions/tagged/vector-tiles](https://stackoverflow.com/questions/tagged/vector-tiles)  
32. Hottest 'javascript' Answers \- Geographic Information Systems Stack Exchange, 10月 13, 2025にアクセス、 [https://gis.stackexchange.com/tags/javascript/hot?filter=all](https://gis.stackexchange.com/tags/javascript/hot?filter=all)  
33. Work with raster data using Earth Engine in BigQuery \- Google Cloud, 10月 13, 2025にアクセス、 [https://cloud.google.com/bigquery/docs/raster-data](https://cloud.google.com/bigquery/docs/raster-data)