# UbuntuでIgH EtherCAT Masterを使う（環境構築とLED点灯）

UbuntuのPCに **IgH EtherCAT Master** を入れ、StarterKitのLEDを動かすまでの手順です。
この資料だけで最後まで進められます。SOEMを使う場合は、[SOEMの資料](Ubuntu_SOEM環境構築手順.md)をご覧ください。

2026年12月25日に、新しく作ったUbuntuの仮想PCとStarterKitの実機で確認しました。

![IgHの流れ](images_linux/02_igh_flow.png)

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

## IgH EtherCAT Masterとは

Linuxのカーネルに組み込んで動かすEtherCATマスターです。

- **カーネルモジュール**が通信を受け持ち、**サービス**として動き続けます。自分のプログラムは、ライブラリを通して使います。
- 状態を調べる `ethercat` コマンドが付いています。
- 一部のLANポートには、専用ドライバーがあります。
- カーネルに合わせてビルドするので、**カーネルが更新されたらビルドし直します**。
- ライセンスは **GPLv2**（ライブラリはLGPLv2.1）です。製品に組み込む場合は、内容を確認してください。

## 0. 確認した環境

| 項目 | 内容 |
|---|---|
| OS | Ubuntu Server 24.04.5 LTS（カーネル 6.8.0-155-generic） |
| IgH EtherCAT Master | 1.7.0 |
| EtherCAT用のLANポート | Intel I350 |
| スレーブ | ArtifactNoise EtherCAT StarterKit 1台（製品コード `0x0103`） |

> **LANポートは2つ用意してください。** 1つはインターネット用、もう1つはEtherCAT専用です。EtherCAT側はスイッチングハブを通さず、StarterKitと直接つなぎます。

## 1. 準備する

### 1-1. 必要なソフトを入れる

**▶ コマンド**

```bash
sudo apt update
sudo apt install -y git build-essential autoconf automake libtool pkg-config \
  ethtool pciutils mokutil linux-headers-$(uname -r)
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

### 1-5. セキュアブートを確認する

**▶ コマンド**

```bash
mokutil --sb-state || true
```

**表示例（入力しません）**

```text
SecureBoot disabled
```

> `SecureBoot enabled` と出た場合、このままではIgHのモジュールを読み込めません。モジュールに署名するか、PCのUEFI設定で無効にする必要があります。無効にすると保護が弱くなるので、会社のPCなどでは管理者に確認してください。

## 2. IgHを入れる

### 2-1. ダウンロードする

**▶ コマンド**

```bash
cd ~
git clone --branch 1.7.0 --depth 1 https://gitlab.com/etherlab.org/ethercat.git
```

### 2-2. ビルドする

まずは、多くのLANポートで使える **generic** ドライバーを使います。

**▶ コマンド**

```bash
cd ~/ethercat
./bootstrap
./configure --prefix=/usr/local --sysconfdir=/etc --disable-8139too --enable-generic
make -j$(nproc) all modules
```

### 2-3. インストールする

**▶ コマンド**

```bash
cd ~/ethercat
sudo make modules_install install
sudo depmod
sudo ldconfig
sudo systemctl daemon-reload
```

> **インストールし直すと、設定ファイル `/etc/ethercat.conf` は初期状態に戻ります。** その場合は、3-1をもう一度行ってください。

## 3. 設定して起動する

### 3-1. 使うLANポートを設定する

1-3で登録したポートを、設定ファイル `/etc/ethercat.conf` に書き込みます。

**▶ コマンド**

```bash
MAC=$(cat /sys/class/net/$ECIF/address)
sudo sed -i "s/^MASTER0_DEVICE=.*/MASTER0_DEVICE=\"$MAC\"/" /etc/ethercat.conf
sudo sed -i "s/^DEVICE_MODULES=.*/DEVICE_MODULES=\"generic\"/" /etc/ethercat.conf
sudo sed -i "s/^UPDOWN_INTERFACES=.*/UPDOWN_INTERFACES=\"$ECIF\"/" /etc/ethercat.conf
grep -E "^(MASTER0|DEVICE|UPDOWN)" /etc/ethercat.conf
```

**表示例（入力しません）**

```text
MASTER0_DEVICE="yy:yy:yy:yy:yy:yy"
DEVICE_MODULES="generic"
UPDOWN_INTERFACES="enp1s0"
```

| 設定 | 意味 |
|---|---|
| `MASTER0_DEVICE` | EtherCATに使うLANポートのMACアドレス |
| `DEVICE_MODULES` | 使うドライバー |
| `UPDOWN_INTERFACES` | 開始時に有効にするポート（genericで必要） |

### 3-2. 起動して、スレーブを探す

**▶ コマンド**

```bash
sudo systemctl start ethercat
sleep 5
systemctl is-active ethercat
sudo ethercat slaves
```

**表示例（入力しません）**

```text
active
0  0:0  PREOP  +  ArtifactNoise_EtherCAT_StarterKit
```

`active` と、スレーブの名前が出れば成功です。

PCの起動時に自動で始めたい場合だけ、次も実行します。

**▶ コマンド**（必要な場合だけ）

```bash
sudo systemctl enable ethercat
```

### 3-3. よく使うコマンド

**▶ コマンド**

```bash
sudo ethercat master     # マスターの状態、リンク、送受信の量
sudo ethercat slaves -v  # スレーブの詳しい情報
sudo ethercat pdos       # 入出力（PDO）の一覧
sudo ethercat cstruct    # C言語用の定義を自動で作る
```

## 4. LEDを動かす

### 4-1. プログラムを作る

[付録](#付録-led_ighc) のコマンドを貼り付けると、`~/led_igh.c` ができます。

### 4-2. ビルドして実行する

**▶ コマンド**

```bash
cd ~
gcc -O2 -Wall led_igh.c -o led_igh -lethercat
sudo ./led_igh 10
```

**表示例（入力しません）**

```text
OP (cycle 20)
data ready (cycle 409)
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

> このサンプルで、StarterKitのLEDが順番に光ることを目で確認しています（2026年12月25日）。

## 5. 専用ドライバーを使う（任意）

専用ドライバーは、通常のネットワーク処理を通さずに送受信します。短い周期で動かしたいときに検討します。

**▶ コマンド**

```bash
lspci -nnk | grep -A3 Ethernet
```

`Kernel driver in use:` に出た名前で判断します。

| 表示された名前 | Ubuntu 24.04（カーネル6.8）とIgH 1.7.0の組み合わせ |
|---|---|
| `igb`（I210、I350など） | 使える。I350で動作を確認 |
| `igc`（I225、I226など） | 6.8用のソースあり。動作は未確認 |
| `e1000e`、`r8169` | 6.8用のソースなし。**genericを使う** |

`igb` の場合は、次のようにビルドし直して切り替えます。インストールで設定が初期状態に戻るので、先に控えを取り、後で戻しています。

**▶ コマンド**（igbの場合だけ）

```bash
sudo systemctl stop ethercat
sudo cp /etc/ethercat.conf /etc/ethercat.conf.bak
cd ~/ethercat
./configure --prefix=/usr/local --sysconfdir=/etc --disable-8139too \
  --enable-generic --enable-igb
make -j$(nproc) all modules
sudo make modules_install install
sudo depmod
sudo systemctl daemon-reload
sudo cp /etc/ethercat.conf.bak /etc/ethercat.conf
sudo sed -i 's/^DEVICE_MODULES=.*/DEVICE_MODULES="igb"/' /etc/ethercat.conf
sudo systemctl start ethercat
sleep 5
sudo ethercat slaves
```

**表示例（入力しません）**

```text
0  0:0  PREOP  +  ArtifactNoise_EtherCAT_StarterKit
```

> 実行中は、`ip -br link` の一覧から `enp1s0` が消えます。IgHがポートを専有しているためで、故障ではありません。`sudo systemctl stop ethercat` で元に戻ります。
> **インターネット用のポートも同じ `igb` の場合は注意してください。** ドライバーを入れ替えるので、通信が一時的に切れることがあります。遠隔操作中は避けてください。

元に戻すときは、`DEVICE_MODULES` を `generic` にします。

**▶ コマンド**（元に戻す場合だけ）

```bash
sudo systemctl stop ethercat
sudo sed -i 's/^DEVICE_MODULES=.*/DEVICE_MODULES="generic"/' /etc/ethercat.conf
sudo systemctl start ethercat
sleep 5
sudo ethercat slaves
```

## 困ったとき

| 症状 | 確認すること |
|---|---|
| `ethercat slaves` に何も出ない | 数秒待ってもう一度実行する。StarterKitの電源とケーブル、`/etc/ethercat.conf` のMACアドレスも確認する |
| `Failed to open master device` と出る | IgHが動いていない。`sudo systemctl start ethercat` を実行する |
| IgHが起動しない | 下のコマンドで記録を見る。`No network cards for EtherCAT specified` なら3-1をやり直す。セキュアブート（1-5）も確認する |
| Ubuntuの更新後にIgHが動かない | カーネルが変わった可能性。古い `~/ethercat` の名前を変えてから、1-1と、2-1～3-1をやり直す |
| 時々データが抜ける | 通常のUbuntuは厳密な周期を保証しない。周期が重要なら、リアルタイムカーネルを検討する |

**▶ コマンド**

```bash
systemctl status ethercat --no-pager
sudo dmesg | grep -i ethercat | tail -20
```

**同じPCでSOEMも使う場合:** 同じLANポートを同時には使えません。SOEMを使う前に、次のコマンドでIgHを止めてください。

**▶ コマンド**（SOEMも使う場合だけ）

```bash
sudo systemctl stop ethercat
```

## 付録: led_igh.c

次の枠を**最初から最後まで**コピーして貼り付けます。最後の `EOF` の行も必要です。

**▶ コマンド**

```bash
cat > ~/led_igh.c <<'EOF'
/* IgH EtherCAT Master: StarterKitのLEDを1個ずつ順番に光らせる
 * 使い方: sudo ./led_igh [秒数]
 */
#include <ecrt.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define VENDOR  0x00000a68
#define PRODUCT 0x00000103

static ec_pdo_entry_info_t entries[] = {
    {0x0001, 0x01, 16},   /* LED_Outputs */
    {0x0002, 0x01, 1},    /* BUZZER      */
    {0x0001, 0x01, 8},    /* Push_SW     */
    {0x0002, 0x01, 8},    /* Toggle_SW   */
};
static ec_pdo_info_t pdos[] = {
    {0x1600, 2, entries + 0},
    {0x1a00, 2, entries + 2},
};
static ec_sync_info_t syncs[] = {
    {0, EC_DIR_OUTPUT, 1, pdos + 0, EC_WD_ENABLE},
    {1, EC_DIR_INPUT,  1, pdos + 1, EC_WD_DISABLE},
    {0xff}
};

static volatile sig_atomic_t run = 1;
static void on_signal(int s) { (void)s; run = 0; }

int main(int argc, char *argv[])
{
    int sec = argc > 1 ? atoi(argv[1]) : 10;
    int i, was_op = 0, ready = 0;
    unsigned int bad = 0;
    struct timespec t;

    signal(SIGINT, on_signal);

    ec_master_t *master = ecrt_request_master(0);
    if (!master) return 1;
    ec_domain_t *domain = ecrt_master_create_domain(master);
    ec_slave_config_t *sc = ecrt_master_slave_config(master, 0, 0, VENDOR, PRODUCT);
    if (!domain || !sc || ecrt_slave_config_pdos(sc, EC_END, syncs)) return 1;

    /* 番号が入力と出力で同じなので、位置（SM・PDO・エントリー）で指定する */
    unsigned int bit;
    int out = ecrt_slave_config_reg_pdo_entry_pos(sc, 0, 0, 0, domain, &bit);
    int buz = ecrt_slave_config_reg_pdo_entry_pos(sc, 0, 0, 1, domain, &bit);
    int psw = ecrt_slave_config_reg_pdo_entry_pos(sc, 1, 0, 0, domain, &bit);
    int tsw = ecrt_slave_config_reg_pdo_entry_pos(sc, 1, 0, 1, domain, &bit);
    if (out < 0 || buz < 0 || psw < 0 || tsw < 0) return 1;

    if (ecrt_master_activate(master)) return 1;
    uint8_t *pd = ecrt_domain_data(domain);
    if (!pd) return 1;

    clock_gettime(CLOCK_MONOTONIC, &t);
    for (i = 0; run && i < sec * 500; i++) {          /* 2 msごと */
        t.tv_nsec += 2000000;
        if (t.tv_nsec >= 1000000000) { t.tv_nsec -= 1000000000; t.tv_sec++; }
        clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &t, NULL);

        ecrt_master_receive(master);
        ecrt_domain_process(domain);

        ec_slave_config_state_t st;
        ec_domain_state_t ds;
        ecrt_slave_config_state(sc, &st);
        ecrt_domain_state(domain, &ds);
        if (st.operational && !was_op) { printf("OP (cycle %d)\n", i); was_op = 1; }
        if (ds.wc_state == EC_WC_COMPLETE && !ready) { ready = 1; printf("data ready (cycle %d)\n", i); }
        if (ds.wc_state != EC_WC_COMPLETE && ready) bad++;   /* そろった後の抜けだけ数える */

        uint16_t led = 1u << (i / 50 % 16);           /* 100 msごとに次のLED */
        EC_WRITE_U16(pd + out, led);
        EC_WRITE_U8(pd + buz, 0);                     /* ブザーは鳴らさない */
        if (ready && i % 500 == 0)
            printf("LED=0x%04x  Push_SW=0x%02x  Toggle_SW=0x%02x\n",
                   led, EC_READ_U8(pd + psw), EC_READ_U8(pd + tsw));

        ecrt_domain_queue(domain);
        ecrt_master_send(master);
    }

    EC_WRITE_U16(pd + out, 0);
    ecrt_domain_queue(domain);
    ecrt_master_send(master);
    nanosleep(&(struct timespec){0, 5000000}, NULL);
    ecrt_release_master(master);
    printf("done: %d cycles, %u errors\n", i, bad);
    return ready ? 0 : 1;
}
EOF
```

## 参考（公式）

- [IgH EtherCAT Master（GitLab）](https://gitlab.com/etherlab.org/ethercat)
- [Ubuntu 24.04 LTS](https://releases.ubuntu.com/noble/)
- [StarterKitの紹介](EtherCAT_StarterKit紹介.md)
- [StarterKitのESIファイル](https://github.com/ArtifactNoise/EtherCAT_ESI)
