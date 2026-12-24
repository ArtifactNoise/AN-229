# CODESYSでEtherCAT機器をスキャンして追加する

Windows PCをソフトPLCとして動かし、LANポートにつないだEtherCATスレーブをスキャンして、プロジェクトに追加するまでの手順です。
CODESYSのインストールは [CODESYS インストール手順](CODESYSインストール手順.md) を見てください。

画像はすべて実際の画面です（2026年12月24日撮影）。PC名、MACアドレスなどは隠しています。

## この記事の環境

| 項目 | 内容 |
|---|---|
| CODESYS | V3.5 SP22 Patch 3（64 bit） |
| PLC | CODESYS Control Win V3 x64（このPC上のソフトPLC） |
| EtherCATマスタ | EtherCAT Master 4.12.0.0 |
| LANポート | イーサネット 3（Intel I350） |
| スレーブ | ArtifactNoise EtherCAT Starter Kit 1台 |
| スレーブの製品コード | `0x0103` |
| ESI | [ArtifactNoise_EtherCAT_StarterKit_0x0103.xml](https://github.com/ArtifactNoise/EtherCAT_ESI/blob/main/ArtifactNoise_EtherCAT_StarterKit_0x0103.xml) |

**始める前に**

- [Npcap](https://npcap.com/) が必要です。Control WinがEtherCATの通信に使います。
- スレーブの電源を入れ、LANケーブルで直接つなぎます。
- 使うLANポートはEtherCAT専用にします。社内LANなどにつながったポートは使わないでください。
- TwinCATなど、同じポートを使う別のEtherCATソフトは止めておきます。

## 1. プロジェクトを作る

**ファイル > 新規プロジェクト** を開きます。

![新規プロジェクト](images_ethercat/01_new_project.png)

1. **標準プロジェクト** を選びます。
2. 名前を入力します。
3. **OK** を押します。

![標準のプロジェクト](images_ethercat/02_standard_project.png)

1. デバイスは **CODESYS Control Win V3 x64** を選びます。
2. 言語は **構造化テキスト (ST)** を選びます。
3. **OK** を押します。

## 2. EtherCATマスタを追加する

![デバイスの追加メニュー](images_ethercat/03_add_device_menu.png)

1. 左のツリーで **Device** を右クリックします。
2. **デバイスの追加** を選びます。

![EtherCAT Masterの選択](images_ethercat/04_add_ethercat_master.png)

1. 検索欄に `EtherCAT Master` と入力します。
2. **EtherCAT Master** を選びます。似た名前の「CXxxxx internal」や「SoftMotion」ではありません。
3. **デバイスの追加** を押し、終わったら **閉じる** を押します。

## 3. GitHubのESIを登録する

ESIは、スレーブの情報が書かれたXMLファイルです。登録しておくと、スキャンした機器をCODESYSが識別できます。

1. [ArtifactNoise/EtherCAT_ESI](https://github.com/ArtifactNoise/EtherCAT_ESI) を開きます。
2. **Code > Download ZIP** でダウンロードし、展開します。

使うのは、製品コード `0x0103` 用の **ArtifactNoise_EtherCAT_StarterKit_0x0103.xml** です。

次にCODESYSで登録します。

![デバイスリポジトリを開く](images_ethercat/05_master_added_tools_menu.png)

1. ツリーに **EtherCAT_Master** が追加されていることを確認します。
2. **ツール > デバイス リポジトリ** を開き、右側の **インストール** を押します。

![ESIファイルの選択](images_ethercat/06_select_esi.png)

1. ファイルの種類を **EtherCAT ESI (\*.xml)** にして、**ArtifactNoise_EtherCAT_StarterKit_0x0103.xml** を選びます。
2. **開く** を押します。

![登録後のデバイスリポジトリ](images_ethercat/07_esi_installed.png)

1. ESIの登録に使った **インストール** ボタンです。
2. **ArtifactNoise_EtherCAT_StarterKit** が登録されました。
3. 「デバイスリポジトリにインストールされたデバイス」と表示されれば成功です。

続けて、製品コードを確認します。

![登録したESIの詳細](images_ethercat/19_esi_detail.png)

1. 登録した機器を選んだまま、**詳細** を押します。
2. IDが `A68_00000103…` なら、製品コード `0x0103` のESIです。

> 画像には、撮影したPCに以前から登録されていた他の機器も写っています。

## 4. ローカルのソフトPLCを起動して接続する

スタートメニューの **CODESYS > CODESYS Control Win V3 - x64** を開くと、ソフトPLCが起動します。
デモ版は約2時間で止まります。止まったら起動し直してください。

CODESYSに戻り、ツリーの **Device** をダブルクリックして **ネットワーク スキャン** を押します。

![PLCの選択](images_ethercat/08_select_plc.png)

1. 自分のPC名を選びます。
2. **OK** を押します。

![PLCに接続できた状態](images_ethercat/09_plc_connected.png)

1. PLCを選び直すときは、ここを押します。
2. ゲートウェイとPLCの丸が両方とも緑になれば、接続できています。

## 5. 使うLANポートを指定する

![EtherCATマスタの設定](images_ethercat/11_master_settings.png)

1. **EtherCAT_Master** をダブルクリックします。
2. **ブラウズ** を押します。

ログイン画面が出たら、PLCのユーザー名とパスワードを入力します。Windowsのパスワードではなく、PLC用に決めたものです。初めて使うPLCでは、代わりにユーザーの作成を求められることがあります。

![PLCのログイン画面](images_ethercat/10_device_login.png)

アダプターの一覧が表示されます。

![ネットワークアダプターの選択](images_ethercat/12_select_adapter.png)

1. スレーブをつないだ **イーサネット 3** を選びます。
2. **OK** を押します。

![アダプター設定後](images_ethercat/13_adapter_set.png)

ネットワーク名が **イーサネット 3** になっていることを確認します。

## 6. PLCにダウンロードする

スキャンの前に、マスタの設定をPLCへ送ります。

![ログイン](images_ethercat/14_online_login.png)

1. **オンライン** メニューを開きます。
2. **ログイン** を選びます。

PLCに別のアプリが入っていると、置き換えの確認が出ます。

![置き換えの確認](images_ethercat/15_download_confirm.png)

> **注意:** 「はい」を押すと、PLCに入っているアプリは置き換わります。必要なものなら、先に元のプロジェクトがあることを確認してください。

ツリーに **Device [接続完了]** と表示されれば完了です。**Application [停止]** のままでもスキャンできます。

## 7. EtherCATをスキャンする

ログインしたまま操作します。

![スキャンメニュー](images_ethercat/16_scan_menu.png)

1. **EtherCAT_Master** を右クリックします。
2. **デバイスの検索** を選びます。

## 8. 見つかった機器を選んで追加する

![スキャン結果](images_ethercat/17_scan_result.png)

1. 見つかった **ArtifactNoise_EtherCAT_StarterKit** を選びます。
2. **プロジェクトにコピー** を押します。

![追加されたスレーブ](images_ethercat/18_slave_added.png)

**EtherCAT_Master** の下にスレーブが入れば完了です。**オンライン > ログアウト** でログアウトし、プロジェクトを保存します。

実際に入出力を動かすには、もう一度ログインして変更をダウンロードし、**デバッグ > 運転** を実行します。続きは [ラダーでLEDを点滅させる手順](CODESYS_LEDを点滅させる手順.md) を見てください。

## 製品コードについて

GitHubには、StarterKit用のESIが2つあります。CODESYSではどちらも同じ名前で表示されるので、製品コードで見分けます。

| ファイル | 製品コード | この記事 |
|---|---|---|
| `ArtifactNoise_EtherCAT_StarterKit_0x0103.xml` | `0x0103` | **使う** |
| `ArtifactNoise_EtherCAT_StarterKit.xml` | `0x0102` | 使わない |

追加したスレーブの製品コードは、スレーブをダブルクリックし、**情報** タブのIDで確認できます。`A68_00000103…` なら `0x0103` です。

## 困ったとき

| 症状 | 確認すること |
|---|---|
| 「デバイスの検索」が選べない、エラーになる | ログインしてダウンロードしたか |
| 何も見つからない | スレーブの電源、ケーブル、LANポートの選択、Npcap |
| 名前が出ない、不明な機器になる | `0x0103` 版のESIを登録したか |
| PLCがスキャンで見つからない | ソフトPLCが起動しているか。デモの2時間制限で止まっていないか |
| アダプターが一覧に出ない | Npcapを入れた後、ソフトPLCを再起動したか |

## 参考

- [ArtifactNoise/EtherCAT_ESI（GitHub）](https://github.com/ArtifactNoise/EtherCAT_ESI)
- [CODESYS Control Win SL（公式ストア）](https://store.codesys.com/en/codesys-control-win-sl-1.html)
