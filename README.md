# AN-229 EtherCAT StarterKit

**スイッチもLEDもブザーも、この1枚に。EtherCATを初めて触る方のための入門用スレーブです。**

## 販売サイト

### 🛒 [AN-229 EtherCAT StarterKit を購入する（ArtifactNoise オンラインストア）](https://artifactnoise.stores.jp/items/6a80bdc4275383192ad82ee2)

LED 16個、プッシュスイッチ 8個、トグルスイッチ 6個、ブザーを載せた完成品です。はんだ付けもマイコンへの書き込みも要りません。
USB Type-Cで給電し、LANケーブルでつなげば、公開中の[手順書](#手順書)を見ながらすぐに試せます。

ご購入前のご質問は、[お問い合わせ](https://artifactnoise.com/contact.html)からお気軽にどうぞ。

![EtherCAT StarterKit](./img/1024x1024/20260617-DSC_0575.png)

[購入](#販売サイト) ｜ [手順書](#手順書) ｜ [EtherCATの仕組み](#ethercatの仕組み) ｜ [操作パネル](#操作パネルwindows) ｜ [ESIファイル](#esiファイル) ｜ [仕様](#仕様) ｜ [PDO](#pdo通信データ) ｜ [設計資料](#設計資料)

## 商品説明

基板上に、表示用LED、ブザー、プッシュスイッチ、トグルスイッチを搭載しています。
EtherCATで制御盤（PLC）を組む際に「どのように試したら良いか」を解決する基板です。

- **デジタル入力の代わりに:** 産業用のデジタルINを購入しなくても、押しボタンや切り替えスイッチを試せます。
- **デジタル出力の代わりに:** 産業用のデジタルOUTの動作を、LEDを見ながら確認できます。
- **次の段階へ:** 簡単な仕組みのスレーブなので、PLC側のマッピングを変更すれば、本場の産業用機器へスムーズに移行できます。

EtherCATで産業機器の開発を行う方が、最初の一歩としてPLCの扱いを学ぶ手助けになればと思い作りました。

![各部の名前](./docs/images_starterkit/02_parts.png)

くわしくは [StarterKitの紹介](./docs/EtherCAT_StarterKit紹介.md)（[PDF](./docs/pdf/EtherCAT_StarterKit紹介.pdf)）をご覧ください。

## 手順書

StarterKitの実機を使い、画面や実行結果を確認しながら作った手順書です。使いたい環境を選んでください。

| 使う環境 | OS | 向いている方 |
|---|---|---|
| **CODESYS** | Windows | ラダーなどのPLCプログラムを、無料の開発環境で試したい |
| **TwinCAT 3** | Windows | Beckhoffの環境で、スレーブの接続を確認したい |
| **SOEM** | Ubuntu | C言語のプログラムから、手軽に動かしたい |
| **IgH EtherCAT Master** | Ubuntu | Linuxで常時運転や短い周期の制御をしたい |

### CODESYS（Windows）

| 順番 | 手順書 | PDF |
|:---:|---|:---:|
| 1 | [CODESYSをインストールする](./docs/CODESYSインストール手順.md) | [PDF](./docs/pdf/CODESYSインストール手順.pdf) |
| 2 | [StarterKitをスキャンして追加する](./docs/CODESYS_EtherCATスキャン手順.md) | [PDF](./docs/pdf/CODESYS_EtherCATスキャン手順.pdf) |
| 3 | [ラダー（LD）でLEDを点滅させる](./docs/CODESYS_LEDを点滅させる手順.md) | [PDF](./docs/pdf/CODESYS_LEDを点滅させる手順.pdf) |

![CODESYSのI/Oマッピング画面](./docs/images_starterkit/04_codesys_mapping.png)

### TwinCAT 3（Windows）

| 順番 | 手順書 | PDF |
|:---:|---|:---:|
| 1 | [TwinCAT 3をインストールする](./docs/TwinCATインストール手順.md) | [PDF](./docs/pdf/TwinCATインストール手順.pdf) |
| 2 | [StarterKitをスキャンする（FreeRun）](./docs/TwinCAT_EtherCATスキャン手順.md) | [PDF](./docs/pdf/TwinCAT_EtherCATスキャン手順.pdf) |

![TwinCATで接続した画面](./docs/images_twincat_scan/08_online.png)

### Linux（Ubuntu 24.04）

どちらも1冊だけで、環境構築からLEDの点灯まで進められます。

| 手順書 | PDF | サンプルコード |
|---|:---:|---|
| [SOEMを使う](./docs/Ubuntu_SOEM環境構築手順.md) | [PDF](./docs/pdf/Ubuntu_SOEM環境構築手順.pdf) | [led_soem.c](./docs/src_linux/led_soem.c) |
| [IgH EtherCAT Masterを使う](./docs/Ubuntu_IgH環境構築手順.md) | [PDF](./docs/pdf/Ubuntu_IgH環境構築手順.pdf) | [led_igh.c](./docs/src_linux/led_igh.c) |

## EtherCATの仕組み

ステータス、PDO、SDO、EEPROMといった言葉を、StarterKitから読み取った実際の値を使って説明しています。

- [StarterKitで学ぶEtherCATの仕組み](./docs/EtherCATの仕組み.md)（[PDF](./docs/pdf/EtherCATの仕組み.pdf)）

![PDOがLEDやスイッチにつながるまで](./docs/images_mechanism/03_pdo_mapping.png)

## 操作パネル（Windows）

PLCのソフトを使わずに、画面のクリックでLEDとブザーを動かし、スイッチの状態を見られる説明用のアプリです。
EtherCATの状態（INIT → PRE-OP → SAFE-OP → OP）も、ボタンで切り替えて試せます。

![操作パネル](./software/StarterKitPanel/panel_3.png)

使い方とプログラムは [StarterKit 操作パネル](./software/StarterKitPanel/README.md) をご覧ください。動かすには、PythonとNpcapが必要です。

## ESIファイル

[EtherCAT_ESI](https://github.com/ArtifactNoise/EtherCAT_ESI) からダウンロードをお願いします。機器の製品コードに合うファイルを使ってください。

| ベンダーID | 製品コード | リビジョン | ESIファイル |
|:---:|:---:|:---:|---|
| `0x0A68` | `0x0103` | `0x0001` | [ArtifactNoise_EtherCAT_StarterKit_0x0103.xml](https://github.com/ArtifactNoise/EtherCAT_ESI/blob/main/ArtifactNoise_EtherCAT_StarterKit_0x0103.xml) |
| `0x0A68` | `0x0102` | `0x0001` | [ArtifactNoise_EtherCAT_StarterKit.xml](https://github.com/ArtifactNoise/EtherCAT_ESI/blob/main/ArtifactNoise_EtherCAT_StarterKit.xml) |

手順書とサンプルコードは、製品コード `0x0103` の機器で確認しています。

## 仕様

| 項目 | 内容 |
|---|---|
| 基板サイズ | 90 mm × 140 mm、厚さ 1.6 mm |
| 電源 | USB Type-C（5 V供給用） |
| 外部電源 | 5 V DC 300 mA（USB電源を使用しない場合、[端子台 SL-6000-V](https://www.satoparts.co.jp/products/search/SL/SL-6000-V)） |
| 通信ポート | パルストランス内蔵Ethernetコネクタ × 2 |
| マイコン | STM32（プログラム書き込み済み） |
| 出力 | LED × 16、ブザー × 1 |
| 入力 | プッシュスイッチ × 8、トグルスイッチ × 6 |
| 状態表示LED | Power、RUN、LINK0、LINK1 |
| テスト | ET9400 CTT（EtherCATコンフォーマンステストツール）でテスト済み |

## PDO（通信データ）

LEDとブザーを制御するRxPDOと、スイッチの状態を取得するTxPDOを備えています。

![PLCとStarterKitがやり取りするデータ](./docs/images_starterkit/03_pdo.png)

| 方向 | PDO | データ構成 | 合計 |
|---|---|---|---:|
| Master → Slave | RxPDO `0x1600` | `LED_Outputs`（16 bit）＋ `BUZZER`（1 bit） | 17 bit |
| Slave → Master | TxPDO `0x1A00` | `Push_SW`（8 bit）＋ `Toggle_SW`（8 bit） | 16 bit |

### RxPDO：出力データ

EtherCATマスターからスレーブへ送信される制御データです。

| オフセット | Index | SubIndex | Name | Data Type | Bit Length | 内容 |
|---:|:---:|:---:|---|:---:|---:|---|
| Bit 0 | `0x0001` | `0x01` | `LED_Outputs` | `UINT` | 16 bit | 16点のLED出力 |
| Bit 16 | `0x0002` | `0x01` | `BUZZER` | `BOOL` | 1 bit | ブザー出力 |

### TxPDO：入力データ

EtherCATスレーブからマスターへ送信される入力状態です。

| オフセット | Index | SubIndex | Name | Data Type | Bit Length | 内容 |
|---:|:---:|:---:|---|:---:|---:|---|
| Bit 0 | `0x0001` | `0x01` | `Push_SW` | `USINT` | 8 bit | 押しボタンスイッチの入力状態 |
| Bit 8 | `0x0002` | `0x01` | `Toggle_SW` | `USINT` | 8 bit | トグルスイッチの入力状態（6点を使用） |

### PDO設定

| 項目 | RxPDO（出力） | TxPDO（入力） |
|---|:---:|:---:|
| PDO Index | `0x1600` | `0x1A00` |
| PDO Name | `Outputs` | `Inputs` |
| Sync Manager | `SM0` | `SM1` |
| Fixed（マッピング固定） | Yes | Yes |
| Mandatory（必須PDO） | Yes | Yes |

## 内容物

- 実装済み基板 1枚
- 3Dプリント出力ケース
- ゴム足、ネジ等

![内容物](./img/1024x1024/20260617-DSC_0581.png)

## 設計資料

- [回路図（PDF）](./PDF/EtherCAT_StarterKit.pdf)
- [基板3Dデータ（STEP）](./3D/EtherCAT_StarterKit.step)
- [ケース3Dデータ（STL）](./3D/StartKit_BOX.stl)

## ご利用上の注意

本製品は、EtherCATの評価、研究、試作、学習および技術検討を目的としたものです。産業機器や設備への組み込み、その他の実運用を前提として設計・認証された製品ではありません。

実運用に使用する場合は、利用者の責任において十分な動作確認、安全性評価および必要な対策を実施してください。本製品の使用または使用不能により生じた損害について、当方は責任を負いかねますので、あらかじめご了承ください。

EtherCAT® は、ドイツのBeckhoff Automation GmbHがライセンスを供与する登録商標であり、特許取得済みの技術です。その他の製品名は、各社の商標または登録商標です。

## ライセンス

[LICENSE](./LICENSE) をご覧ください。
