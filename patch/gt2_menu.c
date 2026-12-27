/*
 * gt2_menu.c - the screen 2 PLAYER BATTLE opens: "Link 2 Players" / "Local". Both go on to the game's own
 * road race / rally screen; g2_menu.mode tells the driver whether that one waits for the other console.
 *
 * Lives behind the arcade menu overlay (which ends at 800535cc; the resident code starts at 8005d5c0). The driver
 * reads it from the EXE's sectors each time that overlay is loaded (g2_overlay): this module, padded to 2048 bytes,
 * then the banners (64 x 171 VRAM words: two of 256 x 85, 4 bits, and a line with their two CLUTs).
 */
typedef unsigned char  u8;
typedef unsigned short u16;
typedef unsigned int   u32;
#define R32(a)  (*(volatile u32 *)(a))

#define SCR_2P       0x80052344
#define PUSH         ((void (*)(u32, u32))0x800157A4)               /* (menu, screen) */
#define SOUND        ((void (*)(int))0x800607A0)
#define LoadImage    ((void (*)(const u16 *, u32, int))0x8007B9D0)
#define DrawSync     ((void (*)(void))0x8007AE90)
#define ListInit     ((void (*)(void *))0x8001B6C0)
#define ListOpen     ((void (*)(void *))0x8001B744)
#define ListClose    ((void (*)(void *))0x8001B7D4)
#define ListRun      ((int (*)(void *, u32))0x8001B84C)
#define ListDraw     ((void (*)(void *, u32, u32))0x8001BB6C)
#define ITEMKIND     0x8004FB4C         /* as the main menu's banners */
#define IMAGE        0x80054800

static void s_open(u32 m, int again);
static int  s_run(u32 m, u32 active);
static void s_draw(u32 m, u32 v);
extern u32 screen[], list[];

/* first in the file: the driver looks at it */
u32 g2_menu[4] = { 0x4D325447, (u32)screen, 1 /* mode: 1 link, 0 local */, (u32)list /* + 20: cursor */ };

u32 screen[21] = { (u32)s_open, (u32)s_run, (u32)s_draw, 0x0010A0FF, (u32)"2PLAYER BATTLE" };

/* banner: u v, CLUT, width height, page (x 640, y 256) */
static u16 ban[2][6] = { { 0x0000, 0x6AA8, 256, 85, 0x1A, 0 }, { 0x5500, 0x6AA9, 256, 85, 0x1A, 0 } };
static u32 obj[2][6];
static u32 items[2][5] = { { 0xFFFF0001, (u32)obj[0], ITEMKIND, (u32)ban[0], 0 },
                           { 0xFFFF0001, (u32)obj[1], ITEMKIND, (u32)ban[1], 1 } };
u32 list[8] = { 0x00020402, 0x00550100, 32, (u32)items, 0x009C00B0, 0, 0, 0 };
static const u16 rect[4] = { 640, 256, 64, 171 };

static void s_open(u32 m, int again)
{
    R32(R32(m + 456) + 20) = 24;
    LoadImage(rect, IMAGE, 0);
    DrawSync();
    ListInit(list);
    ((u8 *)list)[20] = g2_menu[2] == 0;
}

static int s_run(u32 m, u32 active)
{
    u32 w = R32(m + 456);
    int k, n = R32(w + 20);
    if (n > 0)
    {
        R32(w + 20) = n - 1;
        if (n == 1)
            ListOpen(list);
    }
    k = ListRun(list, active ? m + 420 : 0);
    if (k == -2)
        return 0;
    SOUND(k == -4 ? 0 : k == -3 ? 6 : k == -1 ? 4 : 3);
    if (k == -4 || k == -3)
        return 0;
    ListClose(list);
    if (k == -1)
        return 2;
    g2_menu[2] = k == 0;
    PUSH(m, SCR_2P);
    return 1;
}

static void s_draw(u32 m, u32 v)
{
    ListDraw(list, R32(v + 8), R32(m + 452));
}
