# CODESYS インストール手順（Windows）

CODESYSが入っていないWindowsに「CODESYS Development System V3」を新しく入れ、付属のソフトPLCでプログラムを動かすまでの手順です。
2026年12月24〜25日に、CODESYSを入れたことのないWindows 11（仮想PC）で実際に行った内容をまとめています。

![インストールの流れ](images_install/00_flow.png)

> **画像について**
> 赤枠と番号の付いた画像は実際の画面です。白背景の図は説明用に作ったものです。
> インストールしたバージョンは 3.5.22.60（SP22 Patch 6）です。「別バージョンを追加する」の2枚だけは、SP22 Patch 3 の環境で撮影しました。

## 0. 事前確認

| 項目 | 公式データシートの記載 |
|---|---|
| OS | Windows 10 / 11（Microsoftのサポート期間内のもの）、64 bit |
| CPU | 2.5 GHz（推奨） |
| メモリ | 8 GB（推奨） |
| 空き容量 | 12 GB（推奨） |
| 料金 | 開発環境はライセンス不要（無料） |

- **空き容量は20 GB以上あると安心です。** 今回は途中で約17 GB、完了後も約14 GB減りました（1.3 GBのセットアップファイルを含む）。
- 管理者権限のあるWindowsアカウントで作業してください。
- 使うPLCが決まっている場合は、**先にPLCメーカーの対応バージョンを確認**してください。最新版が対応しているとは限りません。

### かかった時間の目安

| 作業 | 今回の時間 |
|---|---|
| ダウンロード（1.3 GB） | 約12分 |
| 必須ソフトの導入 | 約1分半 |
| 本体のインストール | 約21分 |

回線やPCの性能によって変わります。

## 1. CODESYS Storeのアカウントを用意する

ダウンロードにはアカウントが必要です。[ログインページ](https://store.codesys.com/en/customer/account/login/)を開きます。

![ストアのログイン画面](images_install/01_store_login.png)

| 番号 | 操作 |
|---|---|
| 1 | アカウントがある場合は、ここからログイン |
| 2 | 会社で使う場合の新規登録。確認に最大2営業日かかることがあります |
| 3 | 個人・学生の新規登録 |

> **注意:** 個人アカウントは、後から法人アカウントに変更できません。

## 2. ダウンロードする

### 2-1. 64 bit版を選ぶ

[CODESYS Development System V3のページ](https://store.codesys.com/en/codesys.html)を開きます。

![ダウンロードページ](images_install/02_download.png)

1. バージョンを確認します（撮影時の最新版は 3.5.22.60）。
2. **Download 64 Bit** を押します。

メーカーから32 bit版を指定されている場合だけ、Download 32 Bit を選びます。

### 2-2. ログインする

ログインしていないと、次の画面が出ます。

![ログインを求める画面](images_install/03_login.png)

1. 登録したメールアドレスとパスワードを入力します。
2. **Sign In** を押します。
3. アカウントがない場合は、**Create Account** から登録します。

### 2-3. 使用許諾に同意する

使用許諾契約が表示されます。内容を読みながら一番下まで送ると、ボタンが現れます。

![使用許諾の一番下](images_install/04_eula.png)

1. 同意する場合は **Accept** を押します。ダウンロードが始まります。

![ダウンロード中](images_install/05_downloading.png)

1. `CODESYS 64 3.5.22.60.exe`（約1.3 GB）の保存が終わるまで待ちます。

## 3. インストールする

### 3-1. セットアップを開始する

ほかのアプリを閉じ、ダウンロードしたファイルをダブルクリックします。

![ユーザーアカウント制御](images_install/06_uac.png)

1. 名前が **CODESYS 64 3.5.22.60** であることを確認します。
2. 発行元が **CODESYS Development GmbH** であることを確認します。
3. **はい** を押します。

確認画面が出ないときは、タスクバーで盾のアイコンが待っていないか見てください。

### 3-2. 必須ソフトを入れる

新しいPCでは、先に必要なソフトの一覧が出ます。すでに入っているものがあれば、一覧の内容は変わります。

![必須ソフトの一覧](images_install/07_required.png)

1. 入るソフトを確認します。
2. **Install** を押します。

| ソフト | 役割 |
|---|---|
| Visual C++ 2015-2022（x64 / x86） | CODESYSの動作に必要なMicrosoftの部品 |
| CODESYS Installer | 更新やアドオンの管理 |
| CodeMeterRuntime64 | ライセンスの管理 |

> 終わると画面がいったん消えます。**次のウィザードが出るまで30秒〜1分ほどかかる**ので、そのまま待ってください。

### 3-3. ウィザードを進める

**最初の画面**

![Welcome画面](images_install/08_welcome.png)

1. **Next** を押します。

**使用許諾（License Agreement）**

![使用許諾の画面](images_install/09_license.png)

1. 内容を読み、同意する場合は **I accept the terms in the license agreement** を選びます。
2. **Next** を押します。

**お知らせ（Release Information）**

![お知らせの画面](images_install/10_release.png)

1. Release Notesのリンクから内容を確認し、**I have read the information** を選びます。
2. **Next** を押します。1を選ぶまでは押せません。

**インストール先（Destination Folder）**

![インストール先の画面](images_install/11_folder.png)

1. 場所を確認します。通常はこのままで構いません。
2. **Next** を押します。

**種類（Setup Type）**

![種類の選択画面](images_install/12_type.png)

1. 迷ったら **Complete** を選びます。
2. **Next** を押します。

**開始の確認（Ready to Install）**

![開始の確認画面](images_install/13_ready.png)

1. **Install** を押します。

### 3-4. 完了まで待つ

![インストール中の画面](images_install/14_installing.png)

1. 今入れているものと、進み具合が表示されます。

> **途中で閉じないでください。** 今回は約21分かかりました。同じ表示のまま、しばらく動かないこともあります。
> 途中で画面が暗くなったら、画面の自動オフかもしれません。マウスを動かして確認してください。

![完了画面](images_install/15_finish.png)

1. **Finish** を押して閉じます。

今回は、Windowsの再起動を求められませんでした。求められた場合は再起動してください。

### 一緒に入るもの

![構成の関係（説明用の図）](images_install/16_components.png)

インストール直後の状態は次のとおりでした。

| 名前 | 直後の状態 |
|---|---|
| CODESYS Gateway V3 | 動作中（Windowsと一緒に自動で起動） |
| CODESYS Control Win V3 - x64（ソフトPLC） | **停止中**（使うときに手動で起動） |

> **EtherCATを使う場合:** 通信に使う **Npcap** は一緒に入りません。別に入れる必要があります。

## 4. 起動する

デスクトップの **CODESYS V3.5 SP22 Patch 6** をダブルクリックします。スタートメニューの **CODESYS** フォルダーからも開けます。

![起動後のスタートページ](images_install/17_start_page.png)

1. インストールしたバージョンが表示されていることを確認します。
2. **新規プロジェクト** から作成を始められます。

この画面が出れば、インストールは完了です。日本語のWindowsでは、最初から日本語で表示されました。

表示言語は **ツール > オプション > 国際設定**（Tools > Options > International Settings）で変更できます。変更後はCODESYSを再起動します。

## 5. 動作確認（任意）

実機がなくても、付属のソフトPLCで試せます。

### 5-1. ソフトPLCを起動する

タスクバー右側の **∧** を押して、隠れているアイコンを表示します。

![ソフトPLCのメニュー](images_install/18_start_plc.png)

1. 「64」と書かれたCODESYS Controlのアイコンを右クリックします。
2. **Start PLC** を選びます。

次の警告が出ます。ソフトPLCは高い権限でプログラムを実行するので、ネットワークからのアクセスを制限するように、という内容です。

![起動時の警告](images_install/19_plc_warning.png)

1. 内容を確認して **OK** を押します。**OKを押すまで、PLCは起動しません。**

### 5-2. プロジェクトを作る

CODESYSのスタートページで **新規プロジェクト** を選びます。

![新規プロジェクトの画面](images_install/20_new_project.png)

1. **標準プロジェクト** を選びます。
2. 名前を入力します（例: `Counter_Test`）。
3. **OK** を押します。

![デバイスと言語の選択](images_install/21_standard.png)

1. **CODESYS Control Win V3 x64** を選びます。
2. **構造化テキスト (ST)** を選びます。
3. **OK** を押します。

### 5-3. プログラムを書く

![プログラムの入力](images_install/22_code.png)

1. 左のツリーの **PLC_PRG** をダブルクリックします。
2. 上の欄（宣言部）の `VAR` と `END_VAR` の間に、変数を追加します。
3. 下の欄（本体）に、処理を書きます。

宣言部:

```iecst
PROGRAM PLC_PRG
VAR
    counter : UINT;
END_VAR
```

本体:

```iecst
counter := counter + 1;
```

### 5-4. ソフトPLCにつなぐ

左のツリーの **Device** をダブルクリックし、**ネットワーク スキャン** を押します。

![スキャンの結果](images_install/23_scan.png)

1. 見つかった自分のPC名を選びます。
2. **OK** を押します。

![接続できた状態](images_install/24_connected.png)

1. 先ほど押した **ネットワーク スキャン** の場所です。
2. ゲートウェイの丸が緑になっていることを確認します。
3. PLCの丸が緑になっていることを確認します。

### 5-5. PLCのユーザーを作る（初回だけ）

**オンライン > ログイン**（Alt+F8）を選びます。初めてつなぐPLCでは、ユーザー管理を有効にするか聞かれます。

![ユーザー管理の確認](images_install/25_user_mgmt.png)

1. **はい** を押します。

![ユーザーの作成](images_install/26_add_user.png)

1. 名前を決めて入力します。
2. 同じパスワードを2か所に入力します。
3. 条件を確認します。**8文字以上で、小文字・大文字・数字・記号をすべて含める**必要があります。
4. **OK** を押します。

続けてログイン画面が出たら、今作った名前とパスワードを入力します。

> これはストアのアカウントとは別の、**このPLC専用**のユーザーです。次回からのログインに必要なので、忘れないように控えてください。

### 5-6. ダウンロードして実行する

![ダウンロードの確認](images_install/27_download_app.png)

1. PLCにまだプログラムがないという確認です。**はい** を押します。

続けて **デバッグ > 運転**（F5）を選びます。

![運転中の画面](images_install/28_run.png)

1. **Application [運転]** と表示されます。
2. `counter` の値が増え続ければ成功です。
3. プログラムの中にも、現在の値が表示されます。

終わるときは **オンライン > ログアウト**（Ctrl+F8）を選びます。ソフトPLCも止める場合は、5-1のメニューで **Stop PLC** を選びます。

> 付属のソフトPLCはデモ版で、**2時間で停止**します。再起動すれば、また使えます。

## 6. 更新・別バージョンの追加

スタートメニューの **CODESYS > CODESYS Installer** を使います。

![CODESYS Installer](images_install/29_installer.png)

| 番号 | できること |
|---|---|
| 1 | このバージョンのCODESYSを起動 |
| 2 | アドオンの追加・更新・削除 |
| 3 | 別バージョンのインストールを追加 |
| 4 | 「読み取り専用モード」のとき、管理者として開き直す |

新しいパッチが出ているときは、バージョン名の右側に更新のボタンが表示されます。

### 別バージョンを追加する

**インストールの追加** を押し、**手動** を選んで **次へ** を押します。

![インストール方法の選択](images_install/30_installer_new.png)

内容を選びます。

![手動セットアップ](images_install/31_installer_manual.png)

1. プラットフォーム（通常は x64）
2. セットアップ（SPのバージョン）
3. バージョン（パッチ）
4. ほかのバージョンとライブラリやデバイス情報を分けたい場合はオン

その後は確認画面に従って進めます。更新の前には、プロジェクトをバックアップしてください。

## 困ったとき

| 症状 | 確認すること |
|---|---|
| ダウンロードが始まらない | ストアにログインし、使用許諾を一番下まで送って **Accept** を押したか |
| セットアップの画面が出てこない | タスクバーに盾のアイコンがないか。必須ソフトの直後なら1分ほど待つ |
| ウィザードで **Next** を押せない | 「I accept…」または「I have read…」を選んだか |
| 途中でエラーになる | 再起動し、管理者として実行し直す。空き容量も確認する |
| Installerで変更できない | 画面下の「管理者として再起動」を押す |
| PLCがスキャンで見つからない | 警告で **OK** を押してソフトPLCを起動したか。下のコマンドで、Gatewayと合わせて `Running` か確認する |
| 2時間ほどで止まる | デモ版の制限。ソフトPLCを再起動する |
| 使いたいPLCが一覧にない | メーカーのデバイス記述ファイルまたはパッケージを追加する |

```powershell
Get-Service *CODESYS* | Format-Table DisplayName, Status, StartType
```

## 参考（公式）

- [CODESYS Development System V3（ストア）](https://store.codesys.com/en/codesys.html)
- [データシート（PDF）](https://us.store.codesys.com/media/n98_media_assets/files/1101000000/2/CODESYS%20Development%20System%20V3_en.pdf)
- [CODESYS Installer: Installing and Starting](https://content.helpme-codesys.com/en/CODESYS%20Installer/_inst_install_setups_and_addons.html)
- [CODESYS Control Win SL（ソフトPLC）](https://store.codesys.com/en/codesys-control-win-sl-1.html)
