# AN-229 EtherCAT StarterKit

![商品画像](./img/1024x1024/20260617-DSC_0575.png)

# 商品説明

EtherCATを初めて触る際に、入門機としてオススメするキットです。

基板上に、表示用LED、ブザー、プッシュスイッチとトグルスイッチを搭載しています。

EtherCATで制御盤（PLC）を組む際に、どのように試したら良いか　を解決する基板です。

産業用のデジタルINを購入せずに、当キットで押しボタンや切り替えスイッチが実現できます。

また、産業用のデジタルOUTの動作確認としても、当キットのLEDを見ながら試すことが出来ます。

簡単な仕組みのEtherCATスレーブ機器ですので、PLC側でマッピングを変更する事で、本場の産業用機器にスムーズに移行できます。

EtherCATで産業機器開発を行う方に向けて、最初の一歩として、PLCの扱いを学ぶ手助けとなればと思い作りました。

# ご利用上の注意 ##

本製品は、EtherCATの評価、研究、試作、学習および技術検討を目的としたものです。産業機器や設備への組み込み、その他の実運用を前提として設計・認証された製品ではありません。

実運用に使用する場合は、利用者の責任において十分な動作確認、安全性評価および必要な対策を実施してください。本製品の使用または使用不能により生じた損害について、当方は責任を負いかねますので、あらかじめご了承ください。


## ESIファイルは ![EtherCAT_ESI](https://github.com/ArtifactNoise/EtherCAT_ESI) よりダウンロードお願いします ##

# 仕様

- 基板サイズ   90mm x 140mm
- USB : Type-C（電源5V供給用）
- 外部電源 : 5VDC@300mA(USB電源を使用しない場合)　![端子台](https://www.satoparts.co.jp/products/search/SL/SL-6000-V)
- 基板厚：1.6mm
- 追加機能：
   - Power用LED 有り
   - RUN/LINK0,1用LED 有り
   - パルストランス内蔵Ethernetコネクタ
   - STM32マイコン仕様（プログラム書き込み済み）
   - LED x 16ch
   - プッシュSW x 8ch
   - トグルSW x 6ch
   - ブザー x 1ch
   - ET9400　CTTテスト済み

# 機能

本デバイスは、LEDおよびブザーを制御するRxPDOと、押しボタンおよびトグルスイッチの状態を取得するTxPDOを備えています。

### RxPDO：出力データ

EtherCATマスターからスレーブへ送信される制御データです。

#### PDO設定

| 項目           |    設定値    | 説明                  |
| ------------ | :-------: | ------------------- |
| PDO方向        |   RxPDO   | マスターからスレーブへの出力      |
| PDO Index    |  `0x1600` | 出力用PDOマッピング         |
| PDO Name     | `Outputs` | PDOの名称              |
| Sync Manager |   `SM0`   | 出力データの転送に使用         |
| Fixed        |    Yes    | PDOマッピングは固定         |
| Mandatory    |    Yes    | 必須PDOとして定義          |
| データ長         |   17 bit  | LED 16 bit＋ブザー1 bit |

#### PDOエントリ

|  オフセット |   Index  | SubIndex | Name          | Data Type | Bit Length | 内容        |
| -----: | :------: | :------: | ------------- | :-------: | ---------: | --------- |
|  Bit 0 | `0x0001` |  `0x01`  | `LED_Outputs` |   `UINT`  |     16 bit | 16点のLED出力 |
| Bit 16 | `0x0002` |  `0x01`  | `BUZZER`      |   `BOOL`  |      1 bit | ブザー出力     |

### TxPDO：入力データ

EtherCATスレーブからマスターへ送信される入力状態です。

#### PDO設定

| 項目           |    設定値   | 説明                            |
| ------------ | :------: | ----------------------------- |
| PDO方向        |   TxPDO  | スレーブからマスターへの入力                |
| PDO Index    | `0x1A00` | 入力用PDOマッピング                   |
| PDO Name     | `Inputs` | PDOの名称                        |
| Sync Manager |   `SM1`  | 入力データの転送に使用                   |
| Fixed        |    Yes   | PDOマッピングは固定                   |
| Mandatory    |    Yes   | 必須PDOとして定義                    |
| データ長         |  16 bit  | Push SW 8 bit＋Toggle SW 8 bit |

#### PDOエントリ

| オフセット |   Index  | SubIndex | Name        | Data Type | Bit Length | 内容             |
| ----: | :------: | :------: | ----------- | :-------: | ---------: | -------------- |
| Bit 0 | `0x0001` |  `0x01`  | `Push_SW`   |  `USINT`  |      8 bit | 押しボタンスイッチの入力状態 |
| Bit 8 | `0x0002` |  `0x01`  | `Toggle_SW` |  `USINT`  |      8 bit | トグルスイッチの入力状態   |

### PDOデータ構成

| 方向             | PDO            | データ構成                                 |     合計 |
| -------------- | -------------- | ------------------------------------- | -----: |
| Master → Slave | RxPDO `0x1600` | `LED_Outputs`（16 bit）＋`BUZZER`（1 bit） | 17 bit |
| Slave → Master | TxPDO `0x1A00` | `Push_SW`（8 bit）＋`Toggle_SW`（8 bit）   | 16 bit |



# 内容物 

![商品画像](./img/1024x1024/20260617-DSC_0581.png)


- 実装済み基板　１枚
- 3Dプリント出力ケース
- ゴム足、ネジ等


# 資料


   ![回路図](./PDF/EtherCAT_StarterKit.pdf)

   ![基板3Dデータ](./3D/EtherCAT_StarterKit.step)　

   ![ケース3Dデータ](./3D/StartKit_BOX.stl)　


##  TwinCATで接続した際の写真


   ![商品画像](./img/640x640/スクリーンショット_2024-08-14_110521.png)

##  CTT（EtherCATコンフォーマンステストツール）でテストした際の写真

   ![商品画像](./img/640x640/スクリーンショット_2024-08-14_111719.png)

# 販売サイト


# トピック
