# ArtifactNoise EtherCAT StarterKit（AN-229）

**スイッチもLEDもブザーも、この1枚に。EtherCATの「最初の1台」に選びやすい入門用スレーブです。**

![EtherCAT StarterKit](images_starterkit/01_hero.png)

EtherCATを試したくても、産業用のデジタル入力やデジタル出力を一式そろえるのは大変です。
StarterKitは、押しボタン、トグルスイッチ、LED、ブザーを1枚の基板に載せました。PCやPLCとLANケーブルでつなげば、入力と出力の両方をすぐに試せます。

**▶ [オンラインストアで購入する（28,000円・送料無料）](https://artifactnoise.stores.jp/items/6a80bdc4275383192ad82ee2)**

## こんな方に

- EtherCATを初めて触る方
- CODESYSなどでPLCのプログラムを学びたい方
- 産業用のI/O機器を買う前に、プログラムの動きを確かめたい方
- 研修や授業で、目に見えて動く教材を探している方

## 特長

### 1. 入力も出力も、これ1台

| 種類 | 数 | できること |
|---|---:|---|
| LED | 16 | 出力の確認、点滅、流れるランプ |
| ブザー | 1 | 警報やお知らせの音 |
| プッシュスイッチ | 8 | 起動・停止などの押しボタン |
| トグルスイッチ | 6 | 自動／手動などの切り替え |

外付けの部品や配線を足さなくても、「ボタンを押したらランプが点く」という制御の基本を試せます。

![各部の名前](images_starterkit/02_parts.png)

### 2. データの構成がシンプル

やり取りするデータは、出力が2つ、入力が2つだけです。PLCの画面で変数を割り当てれば、すぐに使えます。

![データの流れ](images_starterkit/03_pdo.png)

### 3. USB Type-Cで動く

電源はUSB Type-Cケーブルでつなげます。端子台から5 V DCを入れることもできます。

### 4. マイコンは書き込み済み

基板にはプログラムを書き込み済みのSTM32マイコンを載せています。ファームウェアを作らなくても、届いてすぐにEtherCATスレーブとして使えます。

### 5. 資料を公開

回路図、基板とケースの3Dデータ、ESIファイル（機器の情報が書かれた設定ファイル）をGitHubで公開しています。スレーブの作りを学ぶ資料にもなります。

## CODESYSで動かしてみました

Windows PCをソフトPLCにして、LANケーブルでつないだ実機のLEDを点滅させました。プログラムはラダー（LD）で、タイマーを2個使っただけです。

![CODESYSのI/Oマッピング画面](images_starterkit/04_codesys_mapping.png)

LEDは `Bit0`～`Bit15` の16点が並びます。使いたいLEDの行に、プログラムの変数を割り当てます。

同じことを試せる手順を、スクリーンショット付きで用意しました。

1. [CODESYSをインストールする](CODESYSインストール手順.md)
2. [StarterKitをスキャンして追加する](CODESYS_EtherCATスキャン手順.md)
3. [ラダーでLEDを点滅させる](CODESYS_LEDを点滅させる手順.md)

LEDが点滅したら、次はこんな課題がおすすめです。

- ボタンを押している間だけLEDを点ける
- 起動ボタンと停止ボタンで、自己保持回路を作る
- 16個のLEDを順番に光らせる
- トグルスイッチで、自動と手動を切り替える

## 仕様

| 項目 | 内容 |
|---|---|
| 型番 | AN-229 |
| 基板サイズ | 90 mm × 140 mm、厚さ1.6 mm |
| 電源 | USB Type-C（5 V）、または外部電源 5 V DC 300 mA |
| 通信ポート | EtherCAT用RJ45 × 2（パルストランス内蔵） |
| EtherCATコントローラー | Microchip LAN9252 |
| マイコン | STM32G431RBT6（プログラム書き込み済み） |
| 出力 | LED × 16、ブザー × 1 |
| 入力 | プッシュスイッチ × 8、トグルスイッチ × 6 |
| 状態表示LED | 電源、RUN、LINK × 2 |
| テスト | EtherCATコンフォーマンステストツール（ET9400 CTT）でテスト済み |

### PDO（通信データ）

| 方向 | PDO | 名前 | 型 | サイズ |
|---|---|---|---|---:|
| PLC → StarterKit | `0x1600` | `LED_Outputs` | UINT | 16 bit |
| PLC → StarterKit | `0x1600` | `BUZZER` | BOOL | 1 bit |
| StarterKit → PLC | `0x1A00` | `Push_SW` | USINT | 8 bit |
| StarterKit → PLC | `0x1A00` | `Toggle_SW` | USINT | 8 bit |

トグルスイッチは6個なので、`Toggle_SW` の8ビットのうち6ビット分を使います。

### 識別情報

| ベンダーID | 製品コード | リビジョン | ESIファイル |
|---|---|---|---|
| `0x0A68` | `0x0103` | `0x0001` | [ArtifactNoise_EtherCAT_StarterKit_0x0103.xml](https://github.com/ArtifactNoise/EtherCAT_ESI/blob/main/ArtifactNoise_EtherCAT_StarterKit_0x0103.xml) |

製品コードが `0x0102` の機器には、[ArtifactNoise_EtherCAT_StarterKit.xml](https://github.com/ArtifactNoise/EtherCAT_ESI/blob/main/ArtifactNoise_EtherCAT_StarterKit.xml) を使います。

## 内容物

- 実装済みの基板 1枚
- 3Dプリント製ケース
- ゴム足、ネジなど

![ケースに入ったStarterKit](images_starterkit/05_case.png)

## ダウンロード

- [製品ページ（GitHub AN-229）](https://github.com/ArtifactNoise/AN-229)
- [ESIファイル](https://github.com/ArtifactNoise/EtherCAT_ESI)
- [回路図（PDF）](https://github.com/ArtifactNoise/AN-229/blob/main/PDF/EtherCAT_StarterKit.pdf)
- [基板の3Dデータ（STEP）](https://github.com/ArtifactNoise/AN-229/blob/main/3D/EtherCAT_StarterKit.step)
- [ケースの3Dデータ（STL）](https://github.com/ArtifactNoise/AN-229/blob/main/3D/StartKit_BOX.stl)

## ご購入

| 商品 | 価格 | 送料 |
|---|---:|---|
| [AN-229 EtherCAT StarterKit](https://artifactnoise.stores.jp/items/6a80bdc4275383192ad82ee2) | 28,000円 | 無料 |

価格と送料は2026年12月24日時点のものです。最新の情報は商品ページでご確認ください。

領収書の発行や、代理店・商社を通したご購入も [ご相談いただけます](https://artifactnoise.stores.jp/news/6a85dac89b4c19d69842471f)。

**もっと学びたい方に:** 同じストアで、書籍「EtherCATマスターブック」の [第1巻](https://artifactnoise.stores.jp/items/5c29dcefc49cf353509aa4cc) と [第2巻](https://artifactnoise.stores.jp/items/67c4df3fb363bc74cbe9868b) の電子版も販売しています。

ご質問は [ArtifactNoiseのお問い合わせページ](https://artifactnoise.com/contact.html) からどうぞ。

## ご利用上の注意

本製品は、EtherCATの評価、研究、試作、学習、技術検討のためのものです。産業機器や設備への組み込みなど、実運用を前提に設計・認証された製品ではありません。
実運用に使う場合は、お客様の責任で動作確認、安全性の評価、必要な対策を行ってください。本製品の使用、または使用できないことで生じた損害について、当方は責任を負いかねます。

EtherCAT® は、ドイツのBeckhoff Automation GmbHがライセンスを供与する登録商標であり、特許取得済みの技術です。
その他の製品名は、各社の商標または登録商標です。
