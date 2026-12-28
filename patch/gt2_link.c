/*
 * gt2_link.c - link-cable (SIO1) 2-player for Gran Turismo 2, Arcade disc v1.1 (SCUS-94455).
 *
 * The link layer is THPS3-NET's (after DUKE-NET). Linked at 0x801DA270, an unused part of the game's
 * persistent data (see STATUS.md) while the arcade menus or a linked race run. The game keeps a time trial's
 * ghost and P2's replay there, so a loader in the resident code (build_patch.py) reads the driver from the disc
 * each time the menus open, and the driver takes itself out before anything else runs unlinked (g2_overlay).
 * Build: build_patch.py (Psy-Q).
 *
 * Model: every screen and the race run in the same resident loop and read both pads once per frame
 * through 800838f8. While linked, each of those reads is a lockstep tick: the pad of port 1 is sent
 * for tick t + DELAY, and tick t uses both consoles' pads (host = P1, guest = P2).
 *
 *  start   both consoles on 2 PLAYER BATTLE's first screen (road race / rally). They exchange options
 *          and garages: Home = the host's, Guest = the guest's, the same on both consoles.
 *  menus   background CD reads finish on the same tick on both: the previews they feed decide
 *          whether a button is accepted.
 *  race    one full-screen view, the local player's; a checksum of both cars every CHK ticks.
 *  end     back on the ARCADE MODE menu (or Link / Local): the console gets its own options and garage back.
 *          If the other console leaves or stops answering, this one goes there by itself (S.back).
 *
 *  messages  'L' on           1 waiting on the 2P screen, 2 exchanging, 0 not there (or not any more)
 *            'O' off16 data   options (host: the whole block; guest: its pad settings)
 *            'M' data         the host's last choice in each menu
 *            'G' off16 data   garage          'R'  all received
 *            'T' epoch t16 load flags type [words] [analog]    pad of tick t
 *            'C' epoch t16 sum                consistency
 */

typedef unsigned char  u8;
typedef unsigned short u16;
typedef unsigned int   u32;
typedef short          s16;

#define R8(a)   (*(volatile u8  *)(a))
#define R16(a)  (*(volatile u16 *)(a))
#define R32(a)  (*(volatile u32 *)(a))

/* ---------------- game (SCUS-94455 v1.1) ---------------- */
#define PadRead       ((int (*)(u32, u32))0x800838F8)   /* (raw pad, out[4]): held, pressed, released, repeat */
#define VblCallbacks  ((void (*)(u32))0x80083094)
#define FlushCache    ((void (*)(void))0x8008C868)
#define IntrCallback  ((void *(*)(int, void (*)(void)))0x8008BC08)
#define VCOUNT        R32(0x801F0440)
#define PADOBJS       0x801F0A40        /* the current pad objects, port 1 and 2 */
#define RAWPAD1       0x801F0A58        /* BIOS pad buffer: status type lo hi */
#define AFTER_CURSOR  0x8005AD82        /* race overlay: after-race menu of 2P: 0 replay 1 try again 2 save replay 3 exit */
#define OPTIONS       0x801C96B0        /* options, records, garage: what the save holds */
#define OPT_SIZE      536               /* the options proper */
#define OPT_PAD       10                /* pad settings, 82 bytes per player */
#define OPT_PADSZ     82
#define HOMEG         0x801CD324
#define GUESTG        0x801D134C
#define GAR_SIZE      16424             /* count, 100 x 164 bytes, 20 bytes */
#define GAR_REC       164
#define RACECFG       0x801D562C
#define CARS          0x800A9428
#define CARSZ         0xB40
#define RACEPAD1      0x800A92C8
#define SYS_BUSY      112               /* ArcadeMenu: CD load running, its poll function and argument */
#define SYS_POLL      116
#define SYS_PARG      120
#define SYS_READING   550              /* a preview owns the CD reader (sys + 548) */
#define TITLES_STATE  0x800EFB00       /* menu graphics read in the background: 3 = done */
#define SCR_COURSE    0x80052590
#define SYS_STACK     464
#define SYS_DEPTH     528
#define SYS_TRANS     530
#define SYS_FRAMES    540
#define MENUMEM       0x801D5374        /* last choice made in each menu: a screen opens on it */
#define MENUMEM_SIZE  7
#define CUR_2P        0x8004FBF0        /* cursor of the 2 PLAYER BATTLE screen (from MENUMEM + 5) */
#define SCR_2P        0x80052344        /* 2 PLAYER BATTLE: road race / rally */

/* ---------------- SIO1 ---------------- */
#define SIO1_DATA   R8(0x1F801050)
#define SIO1_STAT   R32(0x1F801054)
#define SIO1_MODE   R16(0x1F801058)
#define SIO1_CTRL   R16(0x1F80105A)
#define SIO1_BAUD   R16(0x1F80105E)
#define I_MASK      R32(0x1F801074)
#define ST_TXRDY    0x0001
#define ST_RXNE     0x0002
#define ST_ERRS     0x0038
#define CT_TXEN     0x0001
#define CT_DTR      0x0002
#define CT_RXEN     0x0004
#define CT_ACK      0x0010
#define CT_RTS      0x0020
#define CT_RESET    0x0040
#define CT_TXIEN    0x0400
#define CT_RXIEN    0x0800
#define BAUD_RELOAD 18                  /* 33868800 / (16 * 18) = 117600 baud */
#define FLAG 0x7E
#define ESC  0x7D
#define TXSIZE 1024
#define RXSIZE 256                      /* full: frames are not acked, the peer resends */
#define CHUNK 128
#define WINDOW 15
#define RTO 20
#define PEER_TIMEOUT 300
#define BEACON 30
#define GAME_TAG 14                     /* netbridge GAME_TAGS: 14 = gt2 */

#ifndef DELAY
#define DELAY 3                         /* ticks (the race runs at 30 fps) */
#endif
#define TRING 16                        /* > 2 * DELAY + 1 */
#define CHK 16
#define NSUM 8
#define STUCK 900                       /* vblanks without the peer's tick: it may be loading from its CD */
#define STUCK_RACE 420                  /* the same with the race running on both */
#define MENUPACK  0x80054000            /* gt2_menu.c and its banners, behind the menu overlay */
#define PACK_LBA  121                   /* where the EXE holds them (build_patch.py) */
#define PACK_SIZE 24576
#define PACK_MAGIC 0x4D325447
#define CdRead        ((void (*)(u32, int, int))0x8007AAD4)
#define TRIANGLE 0x0100                 /* in PadRead's words */
#define MSGMAX 124
#define PKMAX 28

typedef struct { u8 load, flags, type; u8 d[22]; } Pk;

static struct
{
    /* link: TX */
    u32 tx_head, tx_send, tx_ack;
    u32 fstart[16];
    u8 tx_seq, una;
    int in_frame;
    u32 last_progress;
    int dupacks;
    u8 ctl_buf[12];
    int ctl_len, ctl_pos;
    int ack_pending, pres_pending, bid_pending;
    u8 ack_val;
    /* link: RX */
    int rx_state, rx_esc, rx_lag, rx_cnt, rx_ok;
    u8 rx_type, rx_val, l1, l2;
    u16 rx_crc;
    u32 tw;
    volatile u32 rxw;
    u32 rxr;
    u8 rx_expect;
    /* link: control */
    u16 ctrl;
    int installed;
    int heard;
    volatile u32 last_rx_vbl;
    u8 my_id, peer_id, new_peer_id;
    volatile int peer_changed;
    int beacon_tick;
    void (*game_vcb)(void);
    /* message parser */
    int m_state, m_len, m_got;
    u8 m_type;
    /* game */
    int role;                           /* 0 unknown, 1 host (P1), 2 guest (P2) */
    int linked;                         /* lockstep running */
    int skip;                           /* the player gave up waiting: local until the screen changes */
    int back;                           /* the session fell: on the way to the menu by itself, pads ignored */
    u32 tv;                             /* vblank of the last tick */
    int race;                           /* race ticks in a row */
    int kept;                           /* own options in keep[] */
    int swapped;                        /* Home holds the host's garage (guest console) */
    u8 rl, lsent, rdone, quitrx, epoch;
    u32 t;
    u32 sys;
    u8 seq, mine;                       /* CD read: number, finished here */
    u32 cd[3], cdv;                     /* what it reads, for a retry; its first vblank */
    u8 lload, rload;                    /* the two flags of this tick */
    struct { u8 type, conn; u16 mask, an[4]; } real[2], cur[2];
    int forced;                         /* the pad objects hold cur[] */
    u32 obj[2];
    u32 rt[TRING];
    Pk lp[TRING], rp[TRING];
    u32 lsum[NSUM], lsumt[NSUM], rsum[NSUM], rsumt[NSUM];
    u32 out2[4];
    u8 keep[OPT_SIZE];
    u8 msg[MSGMAX + 4];
    u8 outbuf[CHUNK];
    u8 rxring[RXSIZE];
    u8 tx_ring[TXSIZE];
} S;

/* read from the emulator probe */
u32 th_stats[24];
/* 0 irq, 1 data frames ok, 2 bad crc, 3 frames sent, 4 retransmits, 5 line errors, 6 sends dropped,
   7 sessions, 8 wait loops, 9 checks, 10 desync tick+1, 11 last end (1 menu 2 desync 3 peer lost
   4 it left 5 stuck), 12 its tick, 13 peer resets, 14 msgs rx, 15 role, 16 linked, 17 tick, 18 CD reads synced, 19 call sites not found,
   20 bytes received, 21 most in one IRQ, 22 checks that differed, 23 tick+1 of the last one */

static u32 irq_off(void)
{
    u32 sr;
    __asm__ volatile ("mfc0 %0, $12" : "=r"(sr));
    __asm__ volatile ("mtc0 %0, $12; nop; nop" : : "r"(sr & ~0x401));
    return sr;
}

static void irq_restore(u32 sr)
{
    __asm__ volatile ("mtc0 %0, $12; nop" : : "r"(sr));
}

static u16 crc_step(u16 c, u8 b)
{
    int i;
    c ^= (u16)b << 8;
    for (i = 0; i < 8; i++)
        c = (c & 0x8000) ? (u16)((c << 1) ^ 0x1021) : (u16)(c << 1);
    return c;
}

static void put32(u8 *p, u32 v)
{
    p[0] = (u8)v; p[1] = (u8)(v >> 8); p[2] = (u8)(v >> 16); p[3] = (u8)(v >> 24);
}

static u32 get32(const u8 *p)
{
    return p[0] | (p[1] << 8) | (p[2] << 16) | ((u32)p[3] << 24);
}

/* =========================== link layer (after DUKE-NET) =========================== */

static int ctl_put(int n, u8 b)
{
    if (b == FLAG || b == ESC)
    {
        S.ctl_buf[n++] = ESC;
        b ^= 0x20;
    }
    S.ctl_buf[n++] = b;
    return n;
}

static void ctl_build(u8 type, u8 val)
{
    u16 c = crc_step(crc_step(0xFFFF, type), val);
    int n = 0;
    S.ctl_buf[n++] = FLAG;
    n = ctl_put(n, type);
    n = ctl_put(n, val);
    n = ctl_put(n, (u8)(c >> 8));
    n = ctl_put(n, (u8)c);
    S.ctl_buf[n++] = FLAG;
    S.ctl_len = n;
    S.ctl_pos = 0;
}

/* push bytes while the UART takes them; interrupts off (ISR or kick) */
static void tx_pump(void)
{
    u8 b;
    while (SIO1_STAT & ST_TXRDY)
    {
        if (!S.in_frame)
        {
            if (S.ctl_pos >= S.ctl_len)
            {
                if (S.ack_pending) { S.ack_pending = 0; ctl_build('A', S.ack_val); }
                else if (S.pres_pending) { S.pres_pending = 0; ctl_build('P', (u8)(1 | (GAME_TAG << 1))); }
                else if (S.bid_pending) { S.bid_pending = 0; ctl_build('B', S.my_id); }
            }
            if (S.ctl_pos < S.ctl_len)
            {
                SIO1_DATA = S.ctl_buf[S.ctl_pos++];
                continue;
            }
        }
        if (S.tx_send < S.tx_ack)
        {
            S.tx_send = S.tx_ack;
            S.in_frame = 0;
        }
        if (S.tx_send >= S.tx_head)
            break;
        b = S.tx_ring[S.tx_send & (TXSIZE - 1)];
        S.tx_send++;
        if (b == FLAG)
        {
            S.in_frame = !S.in_frame;
            if (!S.in_frame)
                th_stats[3]++;
        }
        SIO1_DATA = b;
    }
    if (S.tx_send < S.tx_head || S.ctl_pos < S.ctl_len || S.ack_pending || S.pres_pending || S.bid_pending)
        S.ctrl |= CT_TXIEN;
    else
        S.ctrl &= ~CT_TXIEN;
    SIO1_CTRL = S.ctrl;
}

static void tx_kick(void)
{
    u32 sr = irq_off();
    if (S.installed)
        tx_pump();
    irq_restore(sr);
}

static void link_reset(void)
{
    u32 sr = irq_off();
    S.tx_head = S.tx_send = S.tx_ack = 0;
    S.tx_seq = S.una = 0;
    S.fstart[0] = 0;
    S.in_frame = 0;
    S.ack_pending = 0;
    S.rx_expect = 0;
    S.rx_state = 0;
    S.rxw = S.rxr = 0;
    S.m_state = 0;
    S.last_progress = VCOUNT;
    irq_restore(sr);
}

static void got_ack(u8 e)
{
    u8 inflight = (u8)(S.tx_seq - S.una);
    u8 adv = (u8)(e - S.una);
    if (adv == 0)
    {
        if (inflight && ++S.dupacks >= 2)
        {
            S.dupacks = -(int)inflight - 2;
            S.tx_send = S.tx_ack;
            S.in_frame = 0;
            S.last_progress = VCOUNT;
            th_stats[4]++;
        }
        return;
    }
    if (adv > inflight)
        return;
    S.dupacks = 0;
    S.una = e;
    S.tx_ack = S.fstart[e & 15];
    S.last_progress = VCOUNT;
}

static void rx_commit(u8 b)
{
    u32 next;
    S.rx_crc = crc_step(S.rx_crc, b);
    if (S.rx_cnt++ == 0)
    {
        S.rx_val = b;
        return;
    }
    if (S.rx_type != 'D')
        return;
    next = (S.tw + 1) & (RXSIZE - 1);
    if (next == S.rxr)
        S.rx_ok = 0;                    /* ring full: drop, the peer resends */
    else
    {
        S.rxring[S.tw] = b;
        S.tw = next;
    }
}

static void rx_end(void)
{
    if (S.rx_lag != 2 || S.rx_cnt == 0)
        return;
    if (S.rx_crc != (u16)((S.l1 << 8) | S.l2))
    {
        th_stats[2]++;
        return;
    }
    S.last_rx_vbl = VCOUNT;
    S.heard = 1;
    if (S.rx_type == 'B')
    {
        if (S.rx_val != S.peer_id)
        {
            S.new_peer_id = S.rx_val;
            S.peer_changed = 1;         /* handled in the main context (service) */
        }
    }
    else if (S.rx_type == 'A')
        got_ack(S.rx_val);
    else if (S.rx_type == 'D' && S.peer_id && !S.peer_changed)
    {
        if (S.rx_val == S.rx_expect && S.rx_ok)
        {
            S.rxw = S.tw;               /* publish */
            S.rx_expect++;
            th_stats[1]++;
        }
        S.ack_val = S.rx_expect;
        S.ack_pending = 1;
    }
}

static void rx_byte(u8 c)
{
    if (c == FLAG)
    {
        if (S.rx_state == 2)
            rx_end();
        S.rx_state = 1;
        S.rx_esc = 0;
        return;
    }
    if (S.rx_state == 0)
        return;
    if (c == ESC)
    {
        S.rx_esc = 1;
        return;
    }
    if (S.rx_esc)
    {
        c ^= 0x20;
        S.rx_esc = 0;
    }
    if (S.rx_state == 1)
    {
        S.rx_type = c;
        S.rx_crc = crc_step(0xFFFF, c);
        S.rx_lag = S.rx_cnt = 0;
        S.rx_ok = 1;
        S.tw = S.rxw;
        S.rx_state = 2;
        return;
    }
    if (S.rx_lag == 2)
    {
        rx_commit(S.l1);
        S.l1 = S.l2;
        S.l2 = c;
    }
    else if (S.rx_lag == 1)
    {
        S.l2 = c;
        S.rx_lag = 2;
    }
    else
    {
        S.l1 = c;
        S.rx_lag = 1;
    }
}

static void sio_isr(void)
{
    u32 k = 0;
    th_stats[0]++;
    SIO1_CTRL = S.ctrl | CT_ACK;
    while (SIO1_STAT & ST_RXNE)
    {
        rx_byte(SIO1_DATA);
        k++;
    }
    th_stats[20] += k;
    if (k > th_stats[21])
        th_stats[21] = k;
    /* receive queue drained: say so by toggling DTR (written by tx_pump below). PCSX-Redux
       reports every CTRL write to its SIO1 peer, and THPS3-NET/tools/sio1pb.py sends the next
       <= 8 bytes only then, so its queue never holds the > 8 bytes it throws away. Nothing
       reads DTR on a real PS1 (bridge or link cable) */
    if (k)
        S.ctrl ^= CT_DTR;

    if (SIO1_STAT & ST_ERRS)
    {
        th_stats[5]++;
        SIO1_CTRL = S.ctrl | CT_ACK;
    }
    tx_pump();
}
/* the vblank callback's list walk (8007d21c): the game's callbacks, the pads (forced to the lockstep
   ones), then our retransmit timer and beacons */
static void pad_get(int i)
{
    u32 o = R32(PADOBJS + 4 * i);
    int k;
    S.obj[i] = o;
    if (!o)
        return;
    S.real[i].type = R8(o + 2);
    S.real[i].conn = R8(o + 3);
    S.real[i].mask = R16(o + 72);
    for (k = 0; k < 4; k++)
        S.real[i].an[k] = R16(o + 74 + 2 * k);
#ifdef FAKEAN                           /* tests: port 1 is a DualShock whose sticks keep moving */
    if (i == 0)
    {
        *(u16 *)&S.real[0] = 0x0107;    /* type, conn */
        S.real[0].mask = 15;
        for (k = 0; k < 4; k++)
            S.real[0].an[k] = (u8)(VCOUNT * 5);
    }
#endif
}

static void pad_put(int i, int real)
{
    u32 o = S.obj[i];
    int k;
    if (!o || o != R32(PADOBJS + 4 * i))
        return;
    R8(o + 2) = real ? S.real[i].type : S.cur[i].type;
    R8(o + 3) = real ? S.real[i].conn : S.cur[i].conn;
    if (real)
        return;
    R16(o + 72) = S.cur[i].mask;
    for (k = 0; k < 4; k++)
        R16(o + 74 + 2 * k) = S.cur[i].an[k];
}

void g2_vsync(u32 list)
{
    if (S.forced)
    {
        pad_put(0, 1);
        pad_put(1, 1);
    }
    VblCallbacks(list);
    pad_get(0);
    pad_get(1);
    if (S.linked || S.back)
    {
        pad_put(0, 0);
        pad_put(1, 0);
        S.forced = 1;
    }
    else
        S.forced = 0;
    if (!S.installed)
        return;
    if (S.tx_seq != S.una && (u32)(VCOUNT - S.last_progress) > RTO)
    {
        S.tx_send = S.tx_ack;           /* go-back-N */
        S.in_frame = 0;
        S.last_progress = VCOUNT;
        th_stats[4]++;
    }
    if (++S.beacon_tick >= BEACON)
    {
        S.beacon_tick = 0;
        S.pres_pending = 1;
        S.bid_pending = 1;
    }
    tx_pump();
}

static void port_up(void)
{
    int i;
    u32 t;
    if (S.installed)
        return;
    link_reset();
    SIO1_CTRL = CT_RESET;
    for (i = 0; i < 100; i++) { }
    SIO1_CTRL = 0;
    SIO1_MODE = 0x004E;                 /* 8N1, x16 */
    SIO1_BAUD = BAUD_RELOAD;
    S.ctrl = CT_TXEN | CT_DTR | CT_RTS | CT_RXEN | CT_RXIEN;
    SIO1_CTRL = S.ctrl | CT_ACK;
    while (SIO1_STAT & ST_RXNE)
        (void)SIO1_DATA;
    /* boot id: vblank count and root counter 0 at the first pad read (differs per console) */
    t = VCOUNT * 2654435761u + R16(0x1F801100) * 40503u;
    S.my_id = (u8)((t >> 24) ^ (t >> 8));
    if (S.my_id == 0)
        S.my_id = 1;
    S.pres_pending = S.bid_pending = 1;
    S.lsent = 0xFF;
    IntrCallback(8, sio_isr);
    I_MASK |= (1 << 8);
    S.installed = 1;
}

/* an overlay change can reset libetc's table: register IRQ8 again */
static void ensure_irq(void)
{
    IntrCallback(8, sio_isr);
    I_MASK |= (1 << 8);
}

static u32 enc(u32 p, u8 b)
{
    if (b == FLAG || b == ESC)
    {
        S.tx_ring[p++ & (TXSIZE - 1)] = ESC;
        b ^= 0x20;
    }
    S.tx_ring[p++ & (TXSIZE - 1)] = b;
    return p;
}

/* wait for the next vblank or new received data, with interrupts on */
static void spin(void)
{
    u32 v = VCOUNT, w = S.rxw, n = 0;
    while (VCOUNT == v && S.rxw == w && ++n < 4000000)
        ;
}

static int room(int n)
{
    return (u8)(S.tx_seq - S.una) < WINDOW && (TXSIZE - (S.tx_head - S.tx_ack)) >= (u32)(2 * n + 12);
}

static void service(void);

/* queue one data frame (n <= CHUNK); 0 if the link stayed stuck for 3 s */
static int send_frame(const u8 *p, int n)
{
    u32 pos, t0;
    u16 c;
    u8 seq;
    int i;

    t0 = VCOUNT;
    while ((u8)(S.tx_seq - S.una) >= WINDOW || (TXSIZE - (S.tx_head - S.tx_ack)) < (u32)(2 * n + 12))
    {
        service();                      /* the peer may be sending too: keep its ring moving */
        spin();                         /* acks come in the ISR */
        if ((u32)(VCOUNT - t0) > 180)
            return 0;
    }
    seq = S.tx_seq;
    pos = S.tx_head;
    S.fstart[seq & 15] = pos;
    S.tx_ring[pos++ & (TXSIZE - 1)] = FLAG;
    c = crc_step(0xFFFF, 'D');
    pos = enc(pos, 'D');
    c = crc_step(c, seq);
    pos = enc(pos, seq);
    for (i = 0; i < n; i++)
    {
        c = crc_step(c, p[i]);
        pos = enc(pos, p[i]);
    }
    pos = enc(pos, (u8)(c >> 8));
    pos = enc(pos, (u8)c);
    S.tx_ring[pos++ & (TXSIZE - 1)] = FLAG;
    S.fstart[(seq + 1) & 15] = pos;
    if (seq == S.una && S.tx_head == S.tx_ack)
        S.last_progress = VCOUNT;
    S.tx_head = pos;
    S.tx_seq = (u8)(seq + 1);
    tx_kick();
    return 1;
}

static int present(void)
{
    return S.installed && S.heard && S.peer_id && (u32)(VCOUNT - S.last_rx_vbl) < PEER_TIMEOUT;
}

/* one message: type len16 payload, split in data frames (the first one carries the header) */
static void msg_send(u8 type, const u8 *p, int n)
{
    int k, i;
    u8 *b = S.outbuf;
    if (!present())
        return;
    b[0] = type;
    b[1] = (u8)n;
    b[2] = (u8)(n >> 8);
    k = n < CHUNK - 3 ? n : CHUNK - 3;
    for (i = 0; i < k; i++)
        b[3 + i] = p[i];
    if (!send_frame(b, k + 3))
        goto drop;
    for (p += k, n -= k; n > 0; p += k, n -= k)
    {
        k = n > CHUNK ? CHUNK : n;
        if (!send_frame(p, k))
            goto drop;
    }
    return;
drop:
    th_stats[6]++;
}

/* =========================== game logic =========================== */

#define JAL(f)  (0x0C000000 | (((u32)(f) >> 2) & 0x3FFFFFF))
#define PADJAL  0x0C020E3E
int g2_padr(u32 raw, u32 out);
#define JALPADR JAL(g2_padr)

static void copy(u32 d, u32 s, int n)
{
    int i;
    for (i = 0; i < n; i++)
        R8(d + i) = R8(s + i);
}

static void say(u8 v)
{
    if (S.lsent != v && present())
    {
        msg_send('L', &v, 1);
        S.lsent = v;
    }
}

static int gar_len(u32 g)
{
    u32 n = R16(g);
    return 4 + (n > 100 ? 100 : n) * GAR_REC;
}

/* the menu overlay's own tables made from options and garages: car lists (power, class) and what is
   unlocked (as 8001d584 does when the main menu opens) */
static void menu_tables(void)
{
    ((void (*)(u32, u32))0x80019F44)(0x800EFB68, HOMEG);
    ((void (*)(u32, u32))0x80019F44)(0x800EFF58, GUESTG);
    ((void (*)(void))0x8001D210)();
    ((void (*)(void))0x8001D418)();
}

/* give the console its own options and garage back */
static void restore(void)
{
    if (S.swapped)
        copy(HOMEG, GUESTG, GAR_SIZE);
    if (S.kept)
        copy(OPTIONS, (u32)S.keep, OPT_SIZE);
    if (S.kept && S.sys)
        menu_tables();
    S.swapped = S.kept = 0;
}

static void unlink(int why)
{
    if (!S.linked)
        return;
    S.linked = 0;
    th_stats[16] = 0;
    th_stats[11] = why;
    th_stats[12] = S.t;
    S.skip = S.back = why != 1;
    S.lsent = 0xFF;
    say(0);
}

static u32 state_sum(void)
{
    u32 s = 0;
    int k, i;
    if (R32(0x80014BE4) >> 26 == 3 && R32(PADOBJS) == RACEPAD1)      /* the race overlay, in a race */
    {
        for (k = 0; k < 2; k++)
            for (i = 4; i < CARSZ; i += 4)
            {
                if (i == 0x804)
                    i = 0x818;          /* the view it is drawn in */
                if (i == 0xAA4)
                    i = 0xB3C;          /* its sounds: the SPU voices they got depend on each console's timing */
                s = s * 31 + R32(CARS + k * CARSZ + i);
            }
        for (i = 0; i < 508; i += 4)    /* race settings and both cars */
            if (i != 0x54)
                s = s * 31 + R32(RACECFG + i);
    }
    else if (S.sys)
    {
        k = R8(S.sys + SYS_DEPTH);      /* + 529 is never set */
        s = (k << 16) + R16(S.sys + SYS_TRANS);
        s = s * 31 + R32(S.sys + SYS_STACK + 4 * (k & 15));
        s = s * 31 + R8(CUR_2P);
        for (i = 0; i < MENUMEM_SIZE; i++)
            s = s * 31 + R8(MENUMEM + i);
        if (R32(S.sys + SYS_STACK + 4 * (k & 15)) == SCR_COURSE)
            s = (s * 31 + R32(0x800F3688)) * 31 + R8(S.sys + 684);      /* course shown; its preview is ready */
    }
    return s;
}

static void compare(void)
{
    int i;
    for (i = 0; i < NSUM; i++)
        if (S.lsumt[i] && S.lsumt[i] == S.rsumt[i])
        {
            th_stats[9]++;
            if (S.lsum[i] != S.rsum[i])
            {
                if (!th_stats[10])
                    th_stats[10] = S.lsumt[i];
                th_stats[22]++;
                th_stats[23] = S.lsumt[i];
            }
            S.lsumt[i] = S.rsumt[i] = 0;
        }
}

static void handle_msg(u8 type, const u8 *p, int n)
{
    u32 f, k, lim;
    int i;
    th_stats[14]++;
    switch (type)
    {
    case 'L':
        S.rl = p[0];
        if (S.linked && !p[0])
            S.quitrx = 1;               /* it left (its last ticks came before this) */
        break;
    case 'O':                           /* only while both exchange (never during a session) */
    case 'G':
        f = p[0] | (p[1] << 8);
        k = n - 2;
        if (n < 3 || S.linked || !S.kept)
            break;
        if (type == 'O')
        {
            lim = S.role == 2 ? OPT_SIZE : OPT_PADSZ;
            if (f + k <= lim)
                copy(OPTIONS + (S.role == 2 ? 0 : OPT_PAD + OPT_PADSZ) + f, (u32)(p + 2), k);
        }
        else if (f + k <= GAR_SIZE)
            copy((S.role == 2 ? HOMEG : GUESTG) + f, (u32)(p + 2), k);
        break;
    case 'M':
        if (n != MENUMEM_SIZE || S.role != 2 || S.linked || !S.kept)
            break;
        for (i = 0; i < n; i++)
            R8(MENUMEM + i) = p[i] & 31;
        break;
    case 'R':
        S.rdone = 1;
        if (S.role == 2)
            S.epoch = p[0];             /* the host's number; its first ticks follow at once */
        break;
    case 'T':
        if (n < 6 || p[0] != S.epoch || n - 3 > (int)sizeof(Pk))
            break;
        f = p[1] | (p[2] << 8);
        i = f & (TRING - 1);
        for (k = 0; (int)k < n - 3; k++)
            ((u8 *)&S.rp[i])[k] = p[3 + k];
        S.rt[i] = f + 1;
        break;
    case 'C':
        if (n != 7 || p[0] != S.epoch)
            break;
        f = p[1] | (p[2] << 8);
        i = (f / CHK) & (NSUM - 1);
        S.rsum[i] = get32(p + 3);
        S.rsumt[i] = f + 1;
        compare();
        break;
    }
}

static void service(void)
{
    u8 c;
    if (!S.installed)
        return;
    if (S.peer_changed)
    {
        u8 id = S.new_peer_id;
        int was = S.peer_id;
        link_reset();
        S.peer_id = id;
        S.peer_changed = 0;
        S.rl = S.rdone = 0;
        S.lsent = 0xFF;
        if (was)
        {
            th_stats[13]++;
            S.quitrx = 1;
        }
        if (S.my_id == id)
        {
            u32 t = R16(0x1F801100) * 40503u + VCOUNT * 2654435761u;
            S.my_id = (u8)(S.my_id + 1 + ((t >> 8) % 254));
            if (!S.my_id) S.my_id = 1;
        }
        S.role = (S.my_id < id) ? 1 : 2;
        th_stats[15] = S.role;
        S.bid_pending = 1;
    }
    while (S.rxr != S.rxw)
    {
        c = S.rxring[S.rxr];
        S.rxr = (S.rxr + 1) & (RXSIZE - 1);
        if (S.m_state == 0) { S.m_type = c; S.m_state = 1; }
        else if (S.m_state == 1) { S.m_len = c; S.m_state = 2; }
        else if (S.m_state == 2)
        {
            S.m_len |= c << 8;
            S.m_got = 0;
            S.m_state = S.m_len > MSGMAX ? 4 : 3;
            if (S.m_len == 0) S.m_state = 0;
        }
        else
        {
            if (S.m_state == 3)
                S.msg[S.m_got] = c;
            if (++S.m_got >= S.m_len)
            {
                if (S.m_state == 3)
                    handle_msg(S.m_type, S.msg, S.m_len);
                S.m_state = 0;
            }
        }
    }
    tx_kick();
}

static int wait_vbl(void)
{
    service();
    spin();
    service();
    return present() && !S.quitrx;
}

/* send a block while receiving the peer's; 0 if the link fell */
static int send_block(u8 type, u32 a, int n)
{
    u8 b[MSGMAX];
    int o, k;
    for (o = 0; o < n; o += k)
    {
        k = n - o > MSGMAX - 2 ? MSGMAX - 2 : n - o;
        b[0] = (u8)o;
        b[1] = (u8)(o >> 8);
        copy((u32)(b + 2), a + o, k);
        while (!room(k + 6))
            if (!wait_vbl())
                return 0;
        msg_send(type, b, k + 2);
        service();
    }
    return 1;
}

static void neutral(Pk *p)
{
    p->load = p->flags = 0;
    p->type = 4;
}

static void pads_idle(void)             /* two digital pads, nothing pressed */
{
    int i;
    for (i = 0; i < 2; i++)
    {
        *(u16 *)&S.cur[i] = 0x0104;     /* type, conn (the struct is only 2-aligned) */
        S.cur[i].mask = 0;
        S.obj[i] = R32(PADOBJS + 4 * i);
    }
}

/* both consoles are on the 2 PLAYER BATTLE screen: exchange the data and start at tick 0 */
static void link_start(void)
{
    int i, ok;
    u8 b;
    u32 t0 = VCOUNT;
    copy((u32)S.keep, OPTIONS, OPT_SIZE);
    S.kept = 1;
    if (S.role == 2)
    {
        copy(GUESTG, HOMEG, GAR_SIZE);
        S.swapped = 1;
    }
    S.epoch = 0;
    S.quitrx = 0;
    S.rdone = 0;                        /* the peer's 'R' only comes after our L2 */
    for (i = 0; i < TRING; i++)
        S.rt[i] = 0;
    for (i = 0; i < NSUM; i++)
        S.lsumt[i] = S.rsumt[i] = 0;
    /* the handshake that lets the peer write into our tables: both have kept their own by now */
    S.lsent = 0xFF;
    say(2);
    while (S.rl != 2)
        if (!wait_vbl() || S.rl == 0 || (u32)(VCOUNT - t0) > STUCK)
            goto fail;
    if (S.role == 1)
        ok = send_block('O', OPTIONS, OPT_SIZE) && send_block('G', HOMEG, gar_len(HOMEG));
    else
        ok = send_block('O', (u32)S.keep + OPT_PAD, OPT_PADSZ) && send_block('G', GUESTG, gar_len(GUESTG));
    if (!ok)
        goto fail;
    if (S.role == 1)
        msg_send('M', (u8 *)MENUMEM, MENUMEM_SIZE);
    i = (u8)(th_stats[7] % 255 + 1);
    if (S.role == 1)
        S.epoch = (u8)i;
    b = (u8)i;
    msg_send('R', &b, 1);
    while (!S.rdone)
        if (!wait_vbl() || S.rl == 0 || (u32)(VCOUNT - t0) > STUCK * 2)
            goto fail;
    S.rdone = 0;
    if (S.role == 2)
        copy(OPTIONS + OPT_PAD + OPT_PADSZ, (u32)S.keep + OPT_PAD, OPT_PADSZ);
    if (R16(HOMEG) > 100) R16(HOMEG) = 0;
    if (R16(GUESTG) > 100) R16(GUESTG) = 0;
    menu_tables();
    R8(CUR_2P) = R8(MENUMEM + 5) == 1;
    S.t = 0;
    for (i = 0; i < TRING; i++)
        neutral(&S.lp[i]);
    for (i = 0; i < DELAY; i++)
    {
        neutral(&S.rp[i]);
        S.rt[i] = i + 1;
    }
    S.seq = S.mine = 0;
    pads_idle();
    R32(S.sys + SYS_FRAMES) = 0;
    R32(S.sys + SYS_FRAMES + 4) = 0;
    th_stats[7]++;
    th_stats[16] = 1;
    S.linked = 1;
    return;
fail:
    restore();
    S.skip = S.back = 1;
    S.lsent = 0xFF;
    say(0);
}

/* port 1's pad since the last read -> packet; returns its length */
static int pack(Pk *p, const u32 *w)
{
    u8 *d = p->d;
    int i;
    p->load = (u8)((S.seq << 1) | S.mine);
    p->flags = 0;
    p->type = S.real[0].conn ? S.real[0].type : 4;
    for (i = 0; i < 4; i++)
        if (w[i] & 0xFFFFFF)
        {
            p->flags |= 1 << i;
            *d++ = (u8)w[i]; *d++ = (u8)(w[i] >> 8); *d++ = (u8)(w[i] >> 16);
        }
    if (S.real[0].mask && S.real[0].conn)
    {
        p->flags |= 16;
        *d++ = (u8)S.real[0].mask;
        for (i = 0; i < 4; i++)
            *d++ = (u8)S.real[0].an[i];
    }
    return d - (u8 *)p;
}

static void unpack(const Pk *p, int port, u32 *w)
{
    const u8 *d = p->d;
    int i;
    for (i = 0; i < 4; i++)
    {
        w[i] = 0;
        if (p->flags & (1 << i))
        {
            w[i] = d[0] | (d[1] << 8) | (d[2] << 16);
            d += 3;
        }
    }
    S.cur[port].type = p->type;
    S.cur[port].conn = 1;
    S.cur[port].mask = 0;
    if (p->flags & 16)
    {
        S.cur[port].mask = *d++;
        for (i = 0; i < 4; i++)
            S.cur[port].an[i] = *d++;
    }
}

/* one lockstep tick: in = port 1 as read here; out/out2 = both players */
static void tick(const u32 *in, u32 *out)
{
    u8 b[4 + sizeof(Pk)];
    u32 t = S.t, g = t + DELAY, w0 = VCOUNT, s;
    int i, n;
    Pk *p = &S.lp[g & (TRING - 1)], *q;
    if (t % CHK == 0)
    {
        i = (t / CHK) & (NSUM - 1);
        s = state_sum();
        S.lsum[i] = s;
        S.lsumt[i] = (t & 0xFFFF) + 1;
        b[0] = S.epoch; b[1] = (u8)t; b[2] = (u8)(t >> 8);
        put32(b + 3, s);
        msg_send('C', b, 7);
        compare();
    }
    n = pack(p, in);
    b[0] = S.epoch; b[1] = (u8)g; b[2] = (u8)(g >> 8);
    for (i = 0; i < n; i++)
        b[3 + i] = ((u8 *)p)[i];
    msg_send('T', b, n + 3);
    i = t & (TRING - 1);
    service();
    if ((u32)(w0 - S.tv) > 30)
        S.race = 0;                     /* something was loaded */
    while (S.rt[i] != (t & 0xFFFF) + 1)
    {
        th_stats[8]++;
        if (!wait_vbl() || (u32)(VCOUNT - w0) > (S.race > 60 ? STUCK_RACE : STUCK))
        {
            unlink(S.quitrx ? 4 : present() ? 5 : 3);
            return;
        }
    }
    p = &S.lp[i];
    q = &S.rp[i];
    unpack(S.role == 1 ? p : q, 0, out);
    unpack(S.role == 1 ? q : p, 1, S.out2);
    S.lload = p->load;
    S.rload = q->load;
    S.obj[0] = R32(PADOBJS);
    S.obj[1] = R32(PADOBJS + 4);
    s = irq_off();
    pad_put(0, 0);
    pad_put(1, 0);
    S.forced = 1;
    irq_restore(s);
    S.t = t + 1;
    th_stats[17] = S.t;
    S.tv = VCOUNT;
}

static void word_at(u32 a, u32 from, u32 to);

/* the session fell: this console alone, whatever its pads do, until it is back on the menu */
static void go_back(int menu, u32 *out)
{
    int i;
    for (i = 0; i < 4; i++)
        out[i] = S.out2[i] = 0;
    pads_idle();
    S.forced = 1;
    if (menu)
    {
        if (VCOUNT - S.tv > 30)         /* screen by screen, as a player would */
        {
            S.tv = VCOUNT;
            out[0] = out[1] = TRIANGLE;
        }
    }
    else if (R32(0x80014BE4) == JALPADR)                /* the race overlay */
    {
        R8(0x800A8B10) = 1;             /* the race or replay is over... */
        R8(0x801EF3A1) = 2;             /* ...skip the after-race menu... */
        if (R32(0x80047718) == 0x02201021)
        {
            R32(0x80047718) = 0x00001021;               /* ...or leave it (its step returns 0) */
            FlushCache();
        }
    }
}

/* first pad read of a frame (every screen's loop, and the race) */
int g2_pad1(u32 raw, u32 out)
{
    int menu = R32(0x800141D4) >> 16 == 0xAE42;         /* the menu overlay */
    u32 in[4], scr;
    int i, hold = 0, top;
    port_up();
    if (menu)
    {
        S.sys = raw - 232;
        i = R8(S.sys + SYS_DEPTH) & 15;
        scr = R32(S.sys + SYS_STACK + 4 * i);
        top = i <= 1 || (R32(MENUPACK) == PACK_MAGIC && scr == R32(MENUPACK + 4));
        if (S.linked && top && R16(S.sys + SYS_TRANS) == 0)
            unlink(1);                  /* same tick on both consoles */
        if (!S.linked && top)
        {
            restore();
            S.skip = S.back = 0;
            say(0);
        }
        if (scr == SCR_2P && R32(MENUPACK) == PACK_MAGIC && !R32(MENUPACK + 8))
            S.skip = 1;                 /* "Local" was chosen */
        service();
        /* "Link 2 Players": the road race / rally screen only answers to TRIANGLE until the other console is here */
        if (!S.linked && !S.skip && scr == SCR_2P)
        {
            hold = 1;
            if (!present())
            {
                S.rl = 0;
                S.lsent = 0xFF;
            }
            /* pair with the screen at rest: the other one may have been here for minutes */
            else if (R32(S.sys + SYS_FRAMES + 4) >= 60 && !R16(S.sys + SYS_TRANS) && !R8(S.sys + SYS_READING)
                && R16(TITLES_STATE) >= 3)
            {
                S.quitrx = 0;           /* left over from an earlier session or a peer reset */
                say(1);
                if (S.rl)
                    link_start();
            }
        }
    }
    else
    {
        S.sys = 0;
        service();
    }
    PadRead(raw, (u32)in);
    if (S.linked)
    {
        u32 r2 = R32(PADOBJS + 4);
        if (r2)
            PadRead(r2 + 12, (u32)S.out2);              /* port 2's own presses are not used */
        tick(in, (u32 *)out);
        /* after-race menu, cursor on "Save Replay": only up and down get through. The two consoles share the
           buttons but not the memory card: one player would write to, or delete from, the other's unseen */
        if (!menu && raw != RACEPAD1 + 12 && R8(AFTER_CURSOR) == 2)
            for (i = 0; i < 4; i++)
            {
                R32(out + 4 * i) &= 3;
                S.out2[i] &= 3;
            }
    }
    if (S.back)
        go_back(menu, (u32 *)out);
    else if (!S.linked)
        for (i = 0; i < 4; i++)
            R32(out + 4 * i) = hold ? in[i] & TRIANGLE : in[i];
    return out;
}

int g2_pad2(u32 raw, u32 out)
{
    int i;
    if (!S.linked && !S.back)
        return PadRead(raw, out);
    for (i = 0; i < 4; i++)
        R32(out + 4 * i) = S.out2[i];
    return out;
}

/* the race decodes each pad in one function, called for P1 then P2 */
int g2_padr(u32 raw, u32 out)
{
    if (raw != RACEPAD1 + 12)
        return g2_pad2(raw, out);
    S.race++;
    return g2_pad1(raw, out);
}

/* The CD reader of the menus: start (state, dest, sector, size) and poll (state, &bytes left): 1 busy,
   2 done, 0 failed (the caller starts again). Linked, "done" comes on the tick on which both consoles
   have reported it, and no progress is shown before: what the previews do next is the same on both. */
#ifndef CDLAG
#define CDLAG 0                         /* tests: a drive this many vblanks slower */
#endif

static int cd_start(u32 fn, u32 a0, u32 a1, u32 a2, u32 a3)
{
    int r = ((int (*)(u32, u32, u32, u32))fn)(a0, a1, a2, a3);
    if (r)
    {
        S.seq = (S.seq + 1) & 127;
        S.mine = 0;
        S.cd[0] = a1;
        S.cd[1] = a2;
        S.cd[2] = a3;
        S.cdv = VCOUNT;
    }
    return r;
}

static int cd_poll(u32 poll, u32 start, u32 a0, int *left)
{
    int r = 1, tmp = -1;
    u8 want;
    if (!S.linked || !S.mine)
    {
        if (!CDLAG || (u32)(VCOUNT - S.cdv) >= CDLAG)
            r = ((int (*)(u32, int *))poll)(a0, &tmp);
#ifndef NOSYNC
        if (S.linked)
        {
            if (r == 2)
                S.mine = 1;
            else if (r == 0)
                ((int (*)(u32, u32, u32, u32))start)(a0, S.cd[0], S.cd[1], S.cd[2]);
        }
        else
#endif
        {
            if (left)
                *left = tmp;
            return r;
        }
    }
    want = (u8)((S.seq << 1) | 1);
    r = S.lload == want && S.rload == want;
    if (left)
        *left = r - 1;                  /* -1 nothing yet, 0 all there */
    th_stats[18] += r;
    return r + 1;
}

int g2_start2(u32 a, u32 b, u32 c, u32 d) { return cd_start(0x80015824, a, b, c, d); }
int g2_poll2(u32 a, int *left)            { return cd_poll(0x80015944, 0x80015824, a, left); }

/* call sites in the arcade menus (start, poll). The twin of this reader in overlay 0 (80048390, 800483CC) is
   left alone: it feeds a loading screen that never reads the pads, so there is no tick to agree on. */
static const u16 st2[] = { 0x37A4, 0x6774, 0x6830, 0x6908, 0x70BC, 0x7E3C, 0 };
static const u16 po2[] = { 0x37C0, 0x67A8, 0x6864, 0x693C, 0x70D4, 0x7E60, 0 };

static void sites(u32 base, const u16 *p, u32 from, u32 to)
{
    for (; *p; p++)
        if (R32(base + *p) == from)
            R32(base + *p) = to;
        else
            th_stats[19]++;             /* never */
}


/* The game records each player's pad for the replay in a stream of 17688 bytes: P1 at 801D5C58, P2 at 801DA170,
   which is where this driver lives. In a linked race both recordings share P1's stream, 8704 bytes each (a full
   one just stops); P2's 252 byte header stays where it was. They cannot be saved to the card (see g2_pad1). */
#define P2REC   0x801D7F54
#define RECHALF 0x2200

static void word_at(u32 a, u32 from, u32 to)
{
    if (R32(a) == from)
        R32(a) = to;
    else if (R32(a) != to)
        th_stats[19]++;                 /* never */
}

#define VSITE   0x8007D21C              /* jal VblCallbacks; jal g2_vsync tells the loader that the driver is in */

/* give the memory back to the game: from here on it is the original one, until the loader reads the driver again */
static void leave(void)
{
    u32 sr;
    unlink(5);
    restore();
    sr = irq_off();
    if (S.forced)
    {
        pad_put(0, 1);
        pad_put(1, 1);
    }
    if (S.installed)
    {
        SIO1_CTRL = CT_RESET;
        I_MASK &= ~(1 << 8);
        IntrCallback(8, 0);
    }
    R32(VSITE) = JAL(VblCallbacks);
    irq_restore(sr);
    FlushCache();
}

/* an overlay was just unpacked at 80010000 (8005db34; called by the loader) */
void g2_overlay(void)
{
    u32 v = VCOUNT;
    int race = R32(0x80014BE4) == PADJAL && R32(0x8004748C) == PADJAL;                  /* 0 */
    int menu = R32(0x800141D0) == PADJAL && R32(0x80014228) == 0x0040F809;              /* 2: ArcadeMenu */
    while ((u32)(VCOUNT - v) < CDLAG)
        ;
    S.sys = 0;
    if (menu)
    {
        R32(VSITE) = JAL(g2_vsync);
        R32(0x800141D0) = JAL(g2_pad1);
        R32(0x800141DC) = JAL(g2_pad2);
        sites(0x80010000, st2, JAL(0x80015824), JAL(g2_start2));
        sites(0x80010000, po2, JAL(0x80015944), JAL(g2_poll2));
        CdRead(MENUPACK, PACK_LBA, PACK_SIZE);
        if (R32(MENUPACK) == PACK_MAGIC)
            R32(0x8004FB3C) = R32(MENUPACK + 4);        /* what 2 PLAYER BATTLE opens */
    }
    else if (!(S.linked || S.back || S.kept) || R32(0x80011F0C) == PADJAL)              /* no session, or 1: the title */
    {
        leave();
        return;
    }
    else if (race)                      /* others come and go between the menus and the race */
    {
        R32(0x80014BE4) = JAL(g2_padr);
        R32(0x8004748C) = JAL(g2_pad1);
        R32(0x80047498) = JAL(g2_pad2);
        if (R8(RACECFG + 10) == 0)                      /* 2 players */
        {
            word_at(0x80012EC0, 0x24064400, 0x24060000 | RECHALF);
            word_at(0x80012F38, 0x24064400, 0x24060000 | RECHALF);
            word_at(0x80012F28, 0x34840BBC, 0x34040000 | (P2REC - 0x801C96B0));
        }
        if (S.linked)
        {
            R32(0x80015AD0) = 0x24020001;               /* one full-screen view... */
            if (S.role == 2)
                R32(0x80015A44) = 0x24050001;           /* ...the second player's */
            /* vibration: car a0's goes to pad a0. Here only the local player's car shakes, and on port 1 */
            R32(0x80013684) = 0x24020000 | (S.role - 1);        /* li v0, role - 1 */
            R32(0x80013688) = 0x14820025;                       /* bne a0, v0, 80013720 */
            R32(0x8001368C) = 0x24020024;                       /* li v0, 36: pad 0 */
            R32(0x80013690) = R32(0x80013694) = R32(0x80013698) = 0;
        }
    }
    FlushCache();
    if (S.installed)
        ensure_irq();
}
