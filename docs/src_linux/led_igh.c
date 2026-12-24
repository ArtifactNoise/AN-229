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
