# UbuntuでSOEMを使う（環境構築とLED点灯）

UbuntuのPCに、EtherCATマスターのライブラリ **SOEM** を入れ、StarterKitのLEDを動かすまでの手順です。
この資料だけで最後まで進められます。IgHを使う場合は、[IgHの資料](Ubuntu_IgH環境構築手順.md)をご覧ください。

2026年12月25日に、新しく作ったUbuntuの仮想PCとStarterKitの実機で確認しました。

![SOEMの流れ](images_linux/01_soem_flow.png)

## この資料の読み方

操作はすべて「端末」（ターミナル）で行います。枠は2種類あります。

| 見出し | 意味 |
|---|---|
| **▶ コマンド** | 枠の中を**そのままコピーして貼り付け、Enterキー**を押します |
| **表示例（入力しません）** | 実行後に画面に出る内容の例です |

- 端末は **Ctrl + Alt + T** で開きます。貼り付けは **Ctrl + Shift + V** です。
- `#` で始まる行は説明です。一緒に貼り付けても問題ありません。
- PDFからページをまたいでコピーすると、文字が崩れることがあります。長いプログラムは、このmdファイルか `src_linux` フォルダーのファイルを使ってください。
- `sudo` の付くコマンドでは、Ubuntuのパスワードを聞かれることがあります。入力しても画面には表示されません。

## SOEMとは

SOEM（Simple Open EtherCAT Master）は、自分のプログラムに組み込んで使うライブラリです。

- ビルドするだけで使えます。常に動かしておくサービスや、カーネルモジュールは要りません。
- スレーブを調べる `slaveinfo` などのサンプルが付いています。
- ライセンスは **GPLv3** または商用です。製品に組み込む場合は、内容を確認してください。

## 0. 確認した環境

| 項目 | 内容 |
|---|---|
| OS | Ubuntu Server 24.04.5 LTS（カーネル 6.8.0-155-generic） |
| SOEM | 2.0.1 |
| EtherCAT用のLANポート | Intel I350 |
| スレーブ | ArtifactNoise EtherCAT StarterKit 1台（製品コード `0x0103`） |

> **LANポートは2つ用意してください。** 1つはインターネット用、もう1つはEtherCAT専用です。EtherCAT側はスイッチングハブを通さず、StarterKitと直接つなぎます。

## 1. 準備する

### 1-1. 必要なソフトを入れる

**▶ コマンド**

```bash
sudo apt update
sudo apt install -y git build-essential cmake ninja-build ethtool
```

### 1-2. EtherCATにつないだLANポートを調べる

**▶ コマンド**

```bash
ip -br link
```

**表示例（入力しません）**

```text
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>
eth0             UP             xx:xx:xx:xx:xx:xx <BROADCAST,MULTICAST,UP,LOWER_UP>
enp1s0           DOWN           yy:yy:yy:yy:yy:yy <BROADCAST,MULTICAST>
```

左端がLANポートの名前です。この例では `eth0` がインターネット用、`enp1s0` がEtherCAT用です。

インターネットに使っているポートは、次のコマンドの `dev` の後ろに出ます。**こちらはEtherCATに使わないでください。**

**▶ コマンド**

```bash
ip route show default
```

### 1-3. ポートの名前を登録する

**この先のコマンドは、ここで登録した名前を使います。** `enp1s0` の部分を、自分のPCの名前に書き換えてから実行してください。

**▶ コマンド**

```bash
ECIF=enp1s0
```

> 端末を閉じると登録は消えます。開き直したときは、このコマンドをもう一度実行してください。

### 1-4. ポートを有効にして、接続を確認する

**▶ コマンド**

```bash
sudo ip link set $ECIF up
sleep 4
sudo ethtool $ECIF | grep -E "Speed|Link detected"
```

**表示例（入力しません）**

```text
	Speed: 100Mb/s
	Link detected: yes
```

`Link detected: yes` と、100Mb/s になっていることを確認します。

## 2. SOEMを入れる

### 2-1. ダウンロードする

**▶ コマンド**

```bash
cd ~
git clone --branch v2.0.1 --depth 1 https://github.com/OpenEtherCATsociety/SOEM.git
```

### 2-2. ビルドする

**▶ コマンド**

```bash
cd ~/SOEM
cmake --preset default
cmake --build --preset default
cmake --install build/default
```

エラーが出ずに終われば完了です。できたものは `~/SOEM/build/default/install` に入ります。

## 3. スレーブを探す

**▶ コマンド**

```bash
sudo ~/SOEM/build/default/install/bin/slaveinfo $ECIF -map
```

**表示例（入力しません）**

```text
ecx_init on enp1s0 succeeded.
1 slaves found and configured.
Calculated workcounter 3

Slave:1
 Name:ArtifactNoise_EtherCAT_StarterKit
 Output size: 17bits
 Input size: 16bits
 State: 4
 （途中省略）
 Man: 00000a68 ID: 00000103 Rev: 00000001
 （途中省略）
PDO mapping according to SII :
  SM0 RXPDO 0x1600 Outputs
     addr b   index: sub bitl data_type    name
  [0x0000.0] 0x0001:0x01 0x10 UNSIGNED16   LED_Outputs
  [0x0002.0] 0x0002:0x01 0x01 BOOLEAN      BUZZER
  SM1 TXPDO 0x1A00 Inputs
     addr b   index: sub bitl data_type    name
  [0x0003.0] 0x0001:0x01 0x08 UNSIGNED8    Push_SW
  [0x0004.0] 0x0002:0x01 0x08 UNSIGNED8    Toggle_SW
```

`1 slaves found` と名前が出れば、通信できています。

> 同じフォルダーの `eepromtool` は、スレーブの設定を書き換えられる道具です。目的がないときは使わないでください。

## 4. LEDを動かす

### 4-1. プログラムを作る

[付録](#付録-led_soemc) のコマンドを貼り付けると、`~/led_soem.c` ができます。

### 4-2. ビルドして実行する

**▶ コマンド**

```bash
cd ~
gcc -O2 -Wall led_soem.c -o led_soem \
  -I ~/SOEM/build/default/install/include \
  -L ~/SOEM/build/default/install/lib -lsoem -lpthread -lrt
sudo ./led_soem $ECIF 10
```

**表示例（入力しません）**

```text
slave 1: ArtifactNoise_EtherCAT_StarterKit  vendor 0x00000a68  product 0x00000103
OP
data ready (cycle 388)
LED=0x0400  Push_SW=0x00  Toggle_SW=0x00
LED=0x0010  Push_SW=0x00  Toggle_SW=0x00
（途中省略）
done: 5000 cycles, 0 errors
```

- 10秒間、LEDを1個ずつ順番に光らせます。途中で止めるときは **Ctrl + C** です。
- `OP` はスレーブが運転状態になった合図です。
- `data ready` までは約0.8秒かかりました。スレーブから入力データがそろうまでの時間です。
- スイッチを操作すると、`Push_SW` と `Toggle_SW` の値で確認できます（表示は1秒ごと）。
- 最後が `0 errors` なら、データの抜けはありません。

## 困ったとき

| 症状 | 確認すること |
|---|---|
| `Usage: slaveinfo ifname` と出る | `ECIF` が消えている。1-3をもう一度実行する |
| `No socket connection` と出る | `sudo` を付けたか。ポートの名前は正しいか |
| `No slaves found!` と出る | StarterKitの電源とケーブル。1-4で `Link detected: yes` になるか |
| `not a StarterKit` と出る | 1台目のスレーブがStarterKit（製品コード `0x0103`）か |
| 時々データが抜ける | 通常のUbuntuは厳密な周期を保証しない。周期が重要なら、リアルタイムカーネルを検討する |

**同じPCでIgHも使っている場合:** 同じLANポートを同時には使えません。先に次のコマンドでIgHを止め、1-4からやり直してください。

**▶ コマンド**（IgHも入れている場合だけ）

```bash
sudo systemctl stop ethercat
```

## 付録: led_soem.c

次の枠を**最初から最後まで**コピーして貼り付けます。最後の `EOF` の行も必要です。

**▶ コマンド**

```bash
cat > ~/led_soem.c <<'EOF'
/* SOEM 2.x: StarterKitのLEDを1個ずつ順番に光らせる
 * 使い方: sudo ./led_soem ネットワーク名 [秒数]
 */
#include "soem/soem.h"
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>

static ecx_contextt ctx;
static uint8 iomap[4096];
static volatile sig_atomic_t run = 1;

static void on_signal(int s) { (void)s; run = 0; }

static int exchange(void)
{
    ecx_send_processdata(&ctx);
    return ecx_receive_processdata(&ctx, EC_TIMEOUTRET);
}

static void set_outputs(uint16 led)
{
    uint8 *out = ctx.slavelist[1].outputs;
    out[0] = led & 0xff;    /* LED 0-7  */
    out[1] = led >> 8;      /* LED 8-15 */
    out[2] = 0;             /* bit0: ブザー（鳴らさない） */
}

int main(int argc, char *argv[])
{
    int sec = argc > 2 ? atoi(argv[2]) : 10;
    int i, wkc, ready = 0, bad = 0, expected;

    if (argc < 2) { printf("usage: %s ifname [sec]\n", argv[0]); return 1; }
    signal(SIGINT, on_signal);

    if (!ecx_init(&ctx, argv[1])) { printf("cannot open %s\n", argv[1]); return 1; }
    if (ecx_config_init(&ctx) <= 0) { printf("no slaves\n"); ecx_close(&ctx); return 1; }

    ec_slavet *s = &ctx.slavelist[1];
    printf("slave 1: %s  vendor 0x%08x  product 0x%08x\n",
           s->name, (unsigned)s->eep_man, (unsigned)s->eep_id);
    if (s->eep_man != 0x0A68 || s->eep_id != 0x0103) {
        printf("not a StarterKit\n"); ecx_close(&ctx); return 1;
    }

    ecx_config_map_group(&ctx, iomap, 0);
    ecx_statecheck(&ctx, 0, EC_STATE_SAFE_OP, EC_TIMEOUTSTATE);
    expected = ctx.grouplist[0].outputsWKC * 2 + ctx.grouplist[0].inputsWKC;

    set_outputs(0);
    exchange();
    ctx.slavelist[0].state = EC_STATE_OPERATIONAL;
    ecx_writestate(&ctx, 0);
    for (i = 0; i < 200 && ctx.slavelist[0].state != EC_STATE_OPERATIONAL; i++) {
        exchange();
        ecx_statecheck(&ctx, 0, EC_STATE_OPERATIONAL, 10000);
        if (ctx.slavelist[0].state != EC_STATE_OPERATIONAL)
            ctx.slavelist[0].state = EC_STATE_NONE;
    }
    if (ctx.slavelist[0].state != EC_STATE_OPERATIONAL) {
        printf("OP failed\n"); ecx_close(&ctx); return 1;
    }
    printf("OP\n");

    for (i = 0; run && i < sec * 500; i++) {          /* 2 msごと */
        set_outputs(1u << (i / 50 % 16));             /* 100 msごとに次のLED */
        wkc = exchange();
        if (wkc >= expected && !ready) { ready = 1; printf("data ready (cycle %d)\n", i); }
        if (wkc < expected && ready) bad++;           /* そろった後の抜けだけ数える */
        if (ready && i % 500 == 0)
            printf("LED=0x%04x  Push_SW=0x%02x  Toggle_SW=0x%02x\n",
                   1u << (i / 50 % 16), s->inputs[0], s->inputs[1]);
        osal_usleep(2000);
    }

    set_outputs(0);
    exchange();
    ctx.slavelist[0].state = EC_STATE_INIT;
    ecx_writestate(&ctx, 0);
    ecx_close(&ctx);
    printf("done: %d cycles, %d errors\n", i, bad);
    return ready ? 0 : 1;
}
EOF
```

## 参考（公式）

- [SOEM（GitHub）](https://github.com/OpenEtherCATsociety/SOEM)
- [SOEMのドキュメント](https://docs.rt-labs.com/soem)
- [Ubuntu 24.04 LTS](https://releases.ubuntu.com/noble/)
- [StarterKitの紹介](EtherCAT_StarterKit紹介.md)
- [StarterKitのESIファイル](https://github.com/ArtifactNoise/EtherCAT_ESI)
