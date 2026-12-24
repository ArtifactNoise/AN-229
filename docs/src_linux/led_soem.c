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
