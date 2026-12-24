# TwinCATでEtherCATスレーブをスキャンする手順（FreeRun）

TwinCAT 3で **ArtifactNoise EtherCAT StarterKit** を見つけて、通信できることを確認するまでの手順です。
PLCのプログラムは使いません。設定用の **Configモード** のまま、**FreeRun** という機能で通信します。

![スキャンの流れ](images_twincat_scan/00_flow.png)

> **画像について**
> 赤枠と番号の付いた画像は実際の画面です。上の流れ図は説明用に作ったものです。
> 2026年12月24日に、TwinCAT 3.1 Build 4024.79で撮影しました。

## 0. 準備

- [TwinCAT 3 インストール手順](TwinCATインストール手順.md)が終わっていること（**4. LANポートにEtherCAT用ドライバーを入れる** まで）
- StarterKitの電源が入っていて、ドライバーを入れたLANポートにつながっていること
- 1台のスレーブに、CODESYSなど別のEtherCATマスタを同時につながないこと

| 項目 | StarterKitの値 |
|---|---|
| ベンダーID | 0x0A68 |
| 製品コード | 0x0103（10進数で259） |
| リビジョン | 0x0001 |
| 使うESI | `ArtifactNoise_EtherCAT_StarterKit_0x0103.xml` |

## 1. ESIファイルを置く

ESIは、スレーブの名前や入出力をTwinCATに教えるファイルです。

[ArtifactNoise/EtherCAT_ESI](https://github.com/ArtifactNoise/EtherCAT_ESI)から `ArtifactNoise_EtherCAT_StarterKit_0x0103.xml` をダウンロードし、次のフォルダーにコピーします。

```text
C:\TwinCAT\3.1\Config\Io\EtherCAT
```

![ESIを置いたフォルダー](images_twincat_scan/01_esi.png)

1. フォルダーの場所を確認します。
2. ESIファイルが入っていることを確認します。

TwinCAT XAEを開いている場合は、閉じてから開き直してください。ESIは起動後に読み込まれます。

## 2. プロジェクトを作る

TwinCAT XAEを開き、**ファイル** → **新規作成** → **プロジェクト** を選びます（Ctrl + Shift + N でも開きます）。

![新しいプロジェクト](images_twincat_scan/02_new_project.png)

1. **TwinCAT Projects** を選びます。
2. 名前を入力します。ここでは `TwinCAT_Scan_Demo` としました。
3. **OK** を押します。

初回は作成に数分かかることがあります。撮影した環境では約2分でした。

## 3. EtherCATのポートを探す

![スキャンのメニュー](images_twincat_scan/03_scan_menu.png)

1. 左の一覧で **I/O** を開きます。
2. **デバイス** を右クリックします。
3. **スキャン** を選びます。

![ヒントの表示](images_twincat_scan/04_hint.png)

1. 「自動的に検出できないタイプのデバイスもあります」という案内です。**OK** を押します。

![見つかったEtherCATポート](images_twincat_scan/05_ethercat_port.png)

1. **EtherCAT** と書かれたポートにチェックが入っていることを確認します。
2. **OK** を押します。

## 4. スレーブをスキャンする

![ボックスのスキャン](images_twincat_scan/06_scan_boxes.png)

1. 「ボックスのスキャン」と出たら **はい** を押します。「ボックス」はスレーブのことです。

## 5. FreeRunを始める

![FreeRunの確認](images_twincat_scan/07_freerun.png)

1. **ボックス 1 (ArtifactNoise_EtherCAT_StarterKit)** が追加されていれば、スキャンは成功です。
2. 「フリーランのアクティベート」と出たら **はい** を押します。

> **注意:** FreeRunを始めると、スレーブとの入出力の通信が始まります。モーターなど動くものをつないでいる場合は、周囲の安全を確かめてください。

## 6. 通信できているか確認する

左の一覧で **ボックス 1** をダブルクリックします。

![オンラインの状態](images_twincat_scan/08_online.png)

1. **オンライン** タブを開きます。
2. 現在の状態が **OP** なら、スレーブは運転状態です。
3. 下の一覧で、次の値を確認します。

| 名前 | 正常な値 | 意味 |
|---|---|---|
| WcState | 0 | データを正しくやり取りできている |
| State | 8 | スレーブがOP状態 |

### 製品コードを確認する

![EtherCATタブ](images_twincat_scan/09_ethercat_tab.png)

1. **EtherCAT** タブを開きます。
2. 製品/リビジョンが **259 / 1** であることを確認します。259は16進数の0x0103です。
3. 置いたESIファイルが使われていることを確認します。

### 入出力を確認する

![プロセスデータタブ](images_twincat_scan/10_process_data.png)

1. **プロセスデータ** タブを開きます。
2. 入力（0x1A00）と出力（0x1600）の2つが表示されます。
3. 下の一覧に、入出力の現在の値が出ます。

| 名前 | 向き | 型 | 内容 |
|---|---|---|---|
| Push_SW | 入力 | USINT | 押しボタン |
| Toggle_SW | 入力 | USINT | トグルスイッチ |
| LED_Outputs | 出力 | UINT | LED 16個（1ビットに1個） |
| BUZZER | 出力 | BIT | ブザー |

## 7. FreeRunを止める

![FreeRunのボタン](images_twincat_scan/11_stop_freerun.png)

1. ツールバーの **フリーラン状態のトグル** を押します。もう一度押すと再開します。

止めるとWcStateが **1** に変わります。オンラインタブの表示はOPのまま残ることがあるので、WcStateで判断してください。

最後に **ファイル** → **すべて保存** で保存します。

## この手順で使わない機能

「構成のアクティブ化（Activate Configuration）」と「Runモードで再起動」は、PLCを動かすときの機能です。スキャンとFreeRunだけなら必要ありません。

## 困ったとき

| 症状 | 確認すること |
|---|---|
| EtherCATのポートが出ない | LANポートにEtherCAT用ドライバーが入っているか。スレーブの電源とケーブル |
| スキャンの項目が押せない | TwinCATがConfigモードか（通知領域のアイコンが青） |
| スレーブの名前が出ず、番号だけになる | ESIを正しいフォルダーに置き、TwinCAT XAEを開き直したか |
| StarterKitなのに別の製品コードになる | 基板のバージョン。0x0102の場合は、同じリポジトリの `ArtifactNoise_EtherCAT_StarterKit.xml` を使う |
| WcStateが1のまま | FreeRunが始まっているか、ケーブルが抜けていないか |

## 英語表示の場合

| 日本語 | 英語 |
|---|---|
| デバイス | Devices |
| スキャン | Scan |
| ボックスのスキャン | Scan for boxes |
| フリーランのアクティベート | Activate Free Run |
| フリーラン状態のトグル | Toggle Free Run State |

## 参考

- [StarterKitの紹介](EtherCAT_StarterKit紹介.md)
- [CODESYSでのスキャン手順](CODESYS_EtherCATスキャン手順.md)
- [Beckhoff：EtherCATの基礎（英語）](https://infosys.beckhoff.com/content/1033/tc3_io_intro/1257993099.html)
