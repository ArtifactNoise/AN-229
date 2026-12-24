# TwinCAT 3 インストール手順（Windows）

BeckhoffのPLC開発環境「TwinCAT 3」を入れて、EtherCAT用のLANポートを設定し、開発画面を起動するまでの手順です。
情報は2026年12月24日時点のものです。

![インストールの流れ](images_twincat/00_flow.png)

> **画像について**
> 赤枠と番号の付いた画像は実際の画面です。上の流れ図は説明用に作ったものです。
> TwinCAT 3.1 Build 4024.79を、Proxmox VE上の仮想マシン（Windows 11 Enterprise評価版）に入れて撮影しました。

## 0. 事前確認

| 項目 | 必要なもの |
|---|---|
| OS | Windows 10 / 11（Windows 11でPLC機能を使うにはBuild 4024.68以降） |
| CPU | 1.8 GHz以上、2コア以上を推奨 |
| メモリ | 4 GB以上 |
| 空き容量 | 10 GB以上 |
| アカウント | myBeckhoffアカウント（ダウンロードに必要） |
| LANポート | EtherCAT専用に1つ。Intel製がおすすめ |

- 管理者権限のあるWindowsアカウントで作業してください。
- 大事なPCに入れる場合は、先にファイルを保存し、復元ポイントを作っておいてください。TwinCATはWindowsの深い部分で動くドライバーを入れます。

### Hyper-VやVBSが有効なPCの場合

Hyper-Vや、Windowsのセキュリティ機能「VBS（仮想化ベースのセキュリティ）」が有効なPCでは、PLCを動かす **Runモードを使えません**。

確認するには、スタートメニューで `msinfo32` を開き、「仮想化ベースのセキュリティ」の行を見ます。「実行中」なら有効です。

VBSを切るとPCの保護が弱くなります。普段使いのPCでは切らずに、別のPCや仮想マシンを使うことをおすすめします。

### Build 4024と4026の違い

| | Build 4024 | Build 4026 |
|---|---|---|
| 入れ方 | 1つのインストーラー | TwinCAT Package Manager |
| ログイン | ダウンロード時だけ | ダウンロード時と、Package Managerのフィード登録時 |

この記事では **4024** を使います。同じPCで、4024のインストーラーとPackage Managerを混ぜて使わないでください。

## 1. ダウンロードする

[Beckhoffのダウンロードページ](https://www.beckhoff.com/en-en/support/download-finder/search-result/?search=TwinCAT%203%20download%20eXtended%20Automation%20Engineering%20%28XAE%29)を開き、myBeckhoffアカウントでログインします。

![ダウンロードページ](images_twincat/01_download.png)

1. **TwinCAT 3 download | eXtended Automation Engineering (XAE)** のバージョンを確認します（撮影時は4024.79）。
2. **EXE** を押して保存します。約1.5 GBあります。

## 2. インストールする

ほかのアプリを閉じて、ダウンロードした `TC31-Full-Setup.3.1.4024.79.exe` を開きます。

![ユーザーアカウント制御](images_twincat/02_uac.png)

1. 発行元が **Beckhoff Automation GmbH & Co. KG** であることを確認します。
2. **はい** を押します。

ウィザードが出るまで、1分ほどかかることがあります。

![ウィザードの最初の画面](images_twincat/03_welcome.png)

1. **Next** を押します。

![使用許諾](images_twincat/04_license.png)

1. 内容を読み、同意できる場合は **I accept the terms in the license agreement** を選びます。
2. **Next** を押します。

![追加ソフトの確認](images_twincat/05_third_party.png)

1. 追加ソフト（Git）を入れるか選びます。複数人で編集する「TwinCAT Multiuser」用なので、使わなければ下の「入れない」で構いません。
2. **Next** を押します。

![セットアップの種類](images_twincat/06_setup_type.png)

1. **Complete** を選びます。開発環境と、PLCを動かすランタイムの両方が入ります。
2. **Next** を押します。

![インストールの開始](images_twincat/07_ready.png)

1. **Install** を押します。

### ドライバーの確認が出たら

![ドライバーの確認](images_twincat/08_driver.png)

1. 発行元がBeckhoffであることを確認します。
2. 「常に信頼する」にチェックを入れておくと、同じ確認が何度も出るのを防げます。
3. **インストール** を押します。

![インストール中](images_twincat/09_progress.png)

1. 進み具合が表示されます。バーが何度か最初に戻りますが、正常です。撮影した環境では、開始から完了まで約7分でした。

![完了](images_twincat/10_finish.png)

1. **Finish** を押します。

![再起動の確認](images_twincat/11_restart.png)

1. 作業中のファイルを保存し、**Yes** を押して再起動します。

## 3. TwinCATが動いているか確認する

![通知領域のTwinCATアイコン](images_twincat/12_tray.png)

1. タスクバー右側の **^** を押します。
2. TwinCATのアイコンがあれば、動いています。

| アイコンの色 | 状態 |
|---|---|
| 青 | Configモード（設定用） |
| 緑 | Runモード（PLCを実行中） |

インストール直後は、青のConfigモードです。

## 4. LANポートにEtherCAT用ドライバーを入れる

`C:\TwinCAT\3.1\System\TcRteInstall.exe` を開きます。確認画面が出たら **はい** を押します。

![LANポートの選択](images_twincat/13_rt_adapter.png)

1. **Compatible devices**（対応品）の中から、EtherCATの機器をつなぐLANポートを選びます。
2. **Install** を押します。

> **注意:** インターネットや社内LANにつないでいるポートは選ばないでください。

![ネットワークドライバーの確認](images_twincat/14_rt_driver.png)

1. 発行元がBeckhoffであることを確認します。
2. **インストール** を押します。

![ドライバーが入った状態](images_twincat/15_rt_installed.png)

1. 選んだポートが **Installed and ready to use devices (realtime capable)** に移れば完了です。

右上の×で閉じます。

## 5. 開発画面を起動する

スタートメニューで **TwinCAT XAE** と入力し、**TwinCAT XAE (TcXaeShell)** を開きます。初回は1分ほどかかります。

![TwinCAT XAE Shell](images_twincat/16_xae_shell.png)

1. TwinCATのバージョンが表示されます。
2. プロジェクトの中身は、左のソリューション エクスプローラーに表示されます。

この画面が出れば、インストールは完了です。

## 困ったとき

| 症状 | 確認すること |
|---|---|
| ダウンロードできない | myBeckhoffにログインしているか |
| Package Managerのフィード登録で「Credentials for this source are invalid」と出る | メールアドレスとパスワード。サイトに入れるのに解決しない場合は、4024のインストーラーを使うか、Beckhoffに問い合わせる |
| Runモードにできない | Hyper-VやVBSが有効になっていないか |
| LANポートが「Incompatible devices」に出る | 対応していないLANポート。Intel製のLANカードを試す |
| 通知領域にアイコンがない | インストール後に再起動したか |

## 参考（公式）

- [TwinCAT 3 インストール説明書（PDF・英語）](https://download.beckhoff.com/download/document/automation/twincat3/TC3_Installation_EN.pdf)
- [TwinCAT 3 製品概要・動作環境（PDF・英語）](https://download.beckhoff.com/download/document/automation/twincat3/Product_overview_EN.pdf)
- [フィード登録エラーのFAQ（英語）](https://infosys.beckhoff.com/content/1033/tc3_installation/15730957835.html)
