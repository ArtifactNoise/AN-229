# StarterKit 操作パネル（Windows）

EtherCAT StarterKit（AN-229）を、画面のクリックで動かす説明用のアプリです。CODESYSやTwinCATは使いません。

![操作画面](panel_3.png)

## 必要なもの

- Windows 10／11（64ビット版）のPCと、StarterKitをつなぐ有線LANポート
- [Npcap](https://npcap.com/)（LANポートで通信するためのドライバー）
- StarterKit（製品コード `0x0103` または `0x0102`。動作は `0x0103` で確認）
- [Python 3.13](https://www.python.org/downloads/)（64ビット版）

## 準備

Npcapは、インストール中の「管理者だけに使用を制限する」のチェックを外したまま入れてください。

次に、このフォルダーをダウンロードし、PowerShellで開いて通信ライブラリを入れます。

```powershell
py -3.13 -m pip install pysoem==1.1.14
```

アプリを起動します。

```powershell
py -3.13 starterkit_panel.py
```

## 使い方

1. StarterKitに給電し、PCとLANケーブルで直接つなぎます。
2. アプリを起動し、StarterKitをつないだLANポートを選んで **スキャン** を押します。

   ![LANポートを選ぶ画面](panel_1.png)

   **EtherCAT** の欄が `True` のポートに、EtherCAT機器がつながっています。

   | 表示 | 意味 |
   |---|---|
   | `True（1台）` | EtherCAT機器から応答があった（カッコ内は台数） |
   | `False` | ケーブルはつながっているが、EtherCAT機器の応答がない |
   | `－` | ケーブルがつながっていない |

3. 見つかった機器を確認し、**この機器を操作する** を押します。

   ![機器を選ぶ画面](panel_2.png)

4. 操作画面で、状態のボタンを **INIT → PRE-OP → SAFE-OP → OP** の順に押し、LEDやブザーをクリックします。いきなり **OP** を押しても、途中の状態を通って進みます。

| 画面 | 動き |
|---|---|
| LED D1～D16 | クリックするたびに点灯／消灯 |
| ブザー | クリックで鳴る、もう一度クリックで止まる |
| プッシュスイッチ | 実機を押している間、画面が光る |
| トグルスイッチ | 実機の状態を表示 |
| 通信しているデータ | やり取りしている値を16進数で表示 |

### EtherCATの状態を切り替える

操作画面の上にあるボタンで、StarterKitの状態を選べます。つないだ直後は **INIT** です。PRE-OP、SAFE-OP、OPと順に押していくと、LEDとブザーを動かせるようになります。

| 状態 | スイッチの読み取り | LED・ブザー | 基板のRUN LED |
|---|:---:|:---:|---|
| INIT（起動直後） | － | － | 消灯 |
| PRE-OP（準備） | － | － | 点滅 |
| SAFE-OP（運転の手前） | － | － | 1回ずつ点滅 |
| OP（運転） | ○ | ○ | 点灯 |

- 上の状態へは、INIT → PRE-OP → SAFE-OP → OP の順に1段ずつ進みます。戻るときは、選んだ状態へ直接移ります。
- EtherCATの一般的な決まりでは、SAFE-OPから入力を読めます。StarterKitがスイッチの値を更新するのはOPの間だけなので、このアプリではOPで表示します。
- OPにしてからスイッチの状態が表示されるまで、約1秒かかります。
- OP以外に切り替えると、LEDとブザーを止めます。
- StarterKitは、状態の切り替えにEtherCATコントローラー（LAN9252）が自動で応答します。OP以外でLEDとブザーを動かさない制限は、このアプリが行っています。

![PRE-OPの画面](panel_4.png)

展示などで、開いてすぐ操作画面を出したいときは、起動するコマンドの末尾に ` --connect` を付けます。前回スキャンできたLANポートを使うので、一度は手動で接続してください。

**切断** を押すか画面を閉じると、LEDとブザーを止めてから終わります。

## ご注意

- CODESYSやTwinCATなど、ほかのEtherCATマスターと同時に使わないでください。
- 最初の画面を開いている間、ケーブルのつながったすべての有線LANポートに、3秒ごとに小さなEtherCATパケットを送ります。台数を読み取るだけで、機器の状態は変えません。
- スキャンは、選んだLANポートの機器を初期状態に戻します。運転中のEtherCAT設備につながったポートでは、スキャンしないでください。
- 説明用のアプリです。通信は約10 ms周期で、Windowsの都合で時間がずれることがあります。設備の制御には使わないでください。

## うまくいかないとき

| 表示 | 確認すること |
|---|---|
| Npcapが必要です | Npcapと `pysoem` をインストールして、アプリを開き直す |
| 機器が見つかりません | 給電、LANケーブル、選んだLANポート、ほかのマスターが動いていないか |
| StarterKit以外の機器があるため、操作できません | StarterKitだけをつなぐ |

## exeを作る

Pythonのない自分のPCで使うときは、exeにできます。動かすPCにもNpcapは必要です。

```powershell
py -3.13 -m pip install pyinstaller
```

```powershell
py -3.13 -m PyInstaller StarterKitPanel.spec
```

`dist` フォルダーに `StarterKitPanel.exe` ができます。

## ライセンス

このアプリのプログラムは、リポジトリの [LICENSE](../../LICENSE) に従います。
通信には [pysoem](https://github.com/bnjmnp/pysoem)（MIT License）を使い、その中に [SOEM](https://github.com/OpenEtherCATsociety/SOEM) が含まれます。
作ったexeにはSOEMが入るため、ほかの方に配る場合は、SOEMのライセンス（EtherCAT Master Licenseの取得を含む条件）を確認してください。このリポジトリでは、exeを配布していません。
