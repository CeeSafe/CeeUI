/* SPDX-License-Identifier: MIT
 *
 * Shows web pages in a CeeUI window with the system's own web view: WebKit on macOS, and WebKitGTK on Linux with X11
 * where it is installed. Nothing is linked: what is not there makes ceeui_page_start give 0, and then the others must
 * not be called. It began in the CeeSafe code editor, whose pages are of the first kind below.
 *
 * There are two kinds of page:
 * - The app's own. Its documents come from the app, by the scheme "ceeui-page", and it talks with the app through a
 *   script. It goes nowhere else: a link is only told. Nothing it stores is kept.
 * - A site's (PAGE_SITE). It loads what is on the web, and has neither the scheme nor a way to talk with the app.
 *
 * All functions but ceeui_page_wait are called on the window's thread. Calls for a page that is closed do nothing. Texts
 * and bytes are copied, so the caller keeps its own; texts are UTF-8, and end with a zero byte where no length is given.
 *
 * ceeui_page_start: gives a number to wait with when there is a web view to use; a higher one each time.
 * ceeui_page_wait: waits, on another thread, until news came after the first `known` of them, and gives how many came
 *   in all; or 0 once ceeui_page_wake was called with that number, or a higher one.
 * ceeui_page_keep: has the sites' pages that are opened with PAGE_KEEPS from now on keep cookies and the like in
 *   `folder`. macOS chooses a folder of its own.
 * ceeui_page_plain: keeps macOS from correcting what is typed in pages, and from putting other quotes and dashes in it.
 *   For the whole program, and to be called before the first page is opened.
 * ceeui_page_open: makes a page over `window` (NSWindow and NSView; Display and Window), hidden until it is placed.
 *   `script` runs in an own page before anything else of each document; a site's has none. Gives the page's number,
 *   never used twice, or 0 when it could not be made.
 * ceeui_page_place: `box` is where it is in the window: left, top, width and height, in points that are `scale` pixels.
 *   What the window shows in the `count` boxes at `holes`, whose places are the window's too, is seen through the page
 *   and gets the pointer there. No two of them overlap. Hidden with `shown` 0, and then the keys are the window's again
 *   if they were the page's.
 * ceeui_page_zoom: draws the page's document larger or smaller, as a browser zooms: 1 is as usual. macOS does from 11 on.
 * ceeui_page_go: loads an address. Those of the scheme "ceeui-page" come back as requests.
 * ceeui_page_do: PAGE_BACK, PAGE_FORWARD, PAGE_RELOAD or PAGE_STOP.
 * ceeui_page_run: runs a script in the page's document.
 * ceeui_page_give: answers a request, once. `headers` are lines of "Name: value".
 * ceeui_page_focus: gives the page the keys, or with 0 gives them back to the window.
 * ceeui_page_undoes: from now on the page's scripts get the keys to undo before anything else does, as they do on Linux
 *   anyway.
 * ceeui_page_undo: presses the keys to undo in the page, or with 1 those to do it again, as the app's menu was used. 0
 *   when this system does not do that.
 * ceeui_page_stands: how the system has the page's window: 1 when that or the app's has the keys, 2 when the system
 *   takes it to be in sight and has it painted, 4 when it does the app's; 0 where that is not known.
 * ceeui_page_next: the kind of the next news, or PAGE_NOTHING, with its page, its request, and how long its text is.
 *   ceeui_page_take then copies that text, `room` bytes at most, and drops the news; it is to follow each news.
 */
#if defined(__linux__)
#define _GNU_SOURCE
#endif
#if defined(__APPLE__)
#define _DARWIN_C_SOURCE
#endif

#include <stddef.h>
#include <stdint.h>

int32_t ceeui_page_start(void);
uint64_t ceeui_page_wait(int32_t waiter, uint64_t known);
void ceeui_page_wake(int32_t waiter);
void ceeui_page_keep(const char *folder);
void ceeui_page_plain(void);
uint32_t ceeui_page_open(uint64_t window, uint64_t view, const char *script, uint32_t flags);
void ceeui_page_place(uint32_t page, const double *box, double scale, int32_t shown, const double *holes, size_t count);
void ceeui_page_zoom(uint32_t page, double zoom);
void ceeui_page_go(uint32_t page, const char *address);
void ceeui_page_do(uint32_t page, int32_t what);
void ceeui_page_run(uint32_t page, const char *script);
void ceeui_page_give(uint64_t request, int32_t status, const char *type, const char *headers, const uint8_t *bytes,
               size_t length);
void ceeui_page_focus(uint32_t page, int32_t on);
void ceeui_page_undoes(uint32_t page);
int32_t ceeui_page_undo(uint32_t page, int32_t again);
uint32_t ceeui_page_stands(uint32_t page);
void ceeui_page_close(uint32_t page);
int32_t ceeui_page_next(uint32_t *page, uint64_t *request, size_t *length);
void ceeui_page_take(uint8_t *into, size_t room);

#define PAGE_NOTHING 0
/* The page's script posted this text to webkit.messageHandlers.ceeui. */
#define PAGE_MESSAGE 1
/* The page wants what is at this address of "ceeui-page". */
#define PAGE_REQUEST 2
/* The page would go to this address, which it is not let. */
#define PAGE_LINK 3
/* The page has the keys now, or, with the text "0", has not any more. */
#define PAGE_KEYS 4
/* The process that held the page ended; the page is blank. */
#define PAGE_GONE 5
/* A site's page: its title, or its address, is this now. */
#define PAGE_TITLE 6
#define PAGE_ADDRESS 7
/* The request's number is how far it is loaded, 0 to 100, with 256 while it loads, 512 when it can go back, and 1024 when
 * it can go forward. */
#define PAGE_STATE 8
/* It could not be loaded: the address, a line's end, and the system's words for why. */
#define PAGE_FAILED 9
/* It would open this address in a new window; none was opened. */
#define PAGE_WINDOW 10
/* It would save what is at this address as a file, or that cannot be shown; nothing was loaded. Own pages tell it too. */
#define PAGE_FILE 11
/* A site's page left this key unused: its name in small letters, or its sign without modifiers. The request's number has 1
 * for Shift, 2 for Control, 4 for Alt and 8 for Command. */
#define PAGE_KEY 12

/* What ceeui_page_open is told of a page. */
#define PAGE_SITE 1u
#define PAGE_KEEPS 2u

/* What ceeui_page_do does. */
#define PAGE_BACK 1
#define PAGE_FORWARD 2
#define PAGE_RELOAD 3
#define PAGE_STOP 4

#define PAGE_SCHEME "ceeui-page"

#if defined(__APPLE__) || defined(__linux__)

#include <dlfcn.h>
#include <pthread.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <time.h>
#include <unistd.h>

/* ---- news, for all systems ---------------------------------------------------------------------------------------- */

struct news {
    struct news *next;
    int32_t kind;
    uint32_t page;
    uint64_t request;
    size_t length;
    char text[];
};

static pthread_mutex_t news_lock = PTHREAD_MUTEX_INITIALIZER;
static struct news *news_first, *news_last;
static pthread_cond_t news_came = PTHREAD_COND_INITIALIZER;
static uint64_t news_count = 1;
static int32_t news_waiters, news_woken;
static uint32_t last_page;

uint64_t ceeui_page_wait(int32_t waiter, uint64_t known) {
    pthread_mutex_lock(&news_lock);
    while (news_woken < waiter && news_count <= known) pthread_cond_wait(&news_came, &news_lock);
    uint64_t count = news_woken < waiter ? news_count : 0;
    pthread_mutex_unlock(&news_lock);
    return count;
}

void ceeui_page_wake(int32_t waiter) {
    pthread_mutex_lock(&news_lock);
    if (waiter > news_woken) news_woken = waiter;
    pthread_cond_broadcast(&news_came);
    pthread_mutex_unlock(&news_lock);
}

static void tell(int32_t kind, uint32_t page, uint64_t request, const char *text) {
    size_t length = text != NULL ? strlen(text) : 0;
    struct news *one = malloc(sizeof *one + length + 1);
    if (one == NULL) return;
    one->next = NULL;
    one->kind = kind;
    one->page = page;
    one->request = request;
    one->length = length;
    if (length > 0) memcpy(one->text, text, length);
    one->text[length] = 0;
    pthread_mutex_lock(&news_lock);
    if (news_last != NULL) news_last->next = one;
    else news_first = one;
    news_last = one;
    news_count++;
    pthread_cond_broadcast(&news_came);
    pthread_mutex_unlock(&news_lock);
}

int32_t ceeui_page_next(uint32_t *page, uint64_t *request, size_t *length) {
    pthread_mutex_lock(&news_lock);
    struct news *one = news_first;
    pthread_mutex_unlock(&news_lock);
    /* Only this thread takes news away, so `one` stays. */
    if (one == NULL) return PAGE_NOTHING;
    *page = one->page;
    *request = one->request;
    *length = one->length;
    return one->kind;
}

void ceeui_page_take(uint8_t *into, size_t room) {
    pthread_mutex_lock(&news_lock);
    struct news *one = news_first;
    if (one != NULL) news_first = one->next;
    if (news_first == NULL) news_last = NULL;
    pthread_mutex_unlock(&news_lock);
    if (one == NULL) return;
    size_t count = one->length < room ? one->length : room;
    if (count > 0) memcpy(into, one->text, count);
    free(one);
}

/* Whether `address` may be the page's own. What a page makes up itself has no other place to come from. */
static int own_address(const char *address) {
    static const char *const known[] = {PAGE_SCHEME ":", "about:", "blob:", "data:"};
    for (size_t i = 0; i < sizeof known / sizeof *known; i++) {
        if (strncmp(address, known[i], strlen(known[i])) == 0) return 1;
    }
    return 0;
}

/* Whether a site's page may go to `address` by itself. Of others, as mail and files on the disk, the app decides. */
static int web_address(const char *address) {
    static const char *const known[] = {"https:", "http:", "about:", "blob:", "data:"};
    for (size_t i = 0; i < sizeof known / sizeof *known; i++) {
        if (strncasecmp(address, known[i], strlen(known[i])) == 0) return 1;
    }
    return 0;
}

/* Tells the address and the reason that a page did not load. */
static void tell_failed(uint32_t page, const char *address, const char *why) {
    size_t first = strlen(address), second = strlen(why);
    char *both = malloc(first + second + 2);
    if (both == NULL) return;
    memcpy(both, address, first);
    both[first] = '\n';
    memcpy(both + first + 1, why, second + 1);
    tell(PAGE_FAILED, page, 0, both);
    free(both);
}

static uint64_t state_of(double progress, int loading, int back, int forward) {
    uint64_t part = progress <= 0 ? 0 : progress >= 1 ? 100 : (uint64_t)(progress * 100);
    return part | (loading ? 256u : 0u) | (back ? 512u : 0u) | (forward ? 1024u : 0u);
}
#endif

#if defined(__APPLE__)
/* ---- macOS -------------------------------------------------------------------------------------------------------- */

/* The app's window keeps every key that is sent to it (lib/std), so a page cannot be a view in it. It is in a
 * window of its own without a border, a child of the app's: that moves with it, and gets its own keys. */

typedef void *object;
typedef void *selector;
typedef struct { double x, y; } point;
typedef struct { double width, height; } size;
typedef struct { point origin; size extent; } rect;

static object (*class_named)(const char *);
static selector (*named)(const char *);
static object (*class_pair)(object, const char *, size_t);
static void (*class_done)(object);
static signed char (*class_method)(object, selector, void (*)(void), const char *);
static object (*path_new)(void);
static void (*path_box)(object, const void *, rect);
static void (*path_drop)(object);
static void *send, *send_super;
#if defined(__x86_64__)
static void *send_rect;
#endif

/* objc_msgSend is called as the method it finds is declared. */
#define SEND(result, ...) ((result(*)(object, selector, ##__VA_ARGS__))send)
static object get(object it, const char *what) { return SEND(object)(it, named(what)); }
static object get1(object it, const char *what, object a) { return SEND(object, object)(it, named(what), a); }
static void do0(object it, const char *what) { SEND(void)(it, named(what)); }
static void do1(object it, const char *what, object a) { SEND(void, object)(it, named(what), a); }
static void do2(object it, const char *what, object a, object b) { SEND(void, object, object)(it, named(what), a, b); }
static void set_flag(object it, const char *what, signed char on) { SEND(void, signed char)(it, named(what), on); }
static object text_of(const char *text) {
    return SEND(object, const char *)(class_named("NSString"), named("stringWithUTF8String:"), text);
}
static const char *utf8(object text) { return text != NULL ? (const char *)get(text, "UTF8String") : NULL; }
static signed char is_a(object it, const char *what) {
    return it != NULL && SEND(signed char, object)(it, named("isKindOfClass:"), class_named(what));
}

struct page {
    struct page *next;
    uint32_t number;
    object parent, view, window, web;
    int shown, undoes, site;
    /* When the last key to undo was pressed that the page was given. */
    double undone;
    rect frame;
};

/* A request that waits for its answer; WebKit must hear nothing of one that it stopped. */
struct wanted {
    struct wanted *next;
    uint64_t number;
    object task;
    object web;
};

static struct page *pages;
static struct wanted *wants;
static uint64_t last_want;
static object page_window_class, page_view_class, page_helper;

static struct page *page_of(uint32_t number) {
    for (struct page *p = pages; p != NULL; p = p->next) if (p->number == number) return p;
    return NULL;
}
static struct page *page_with_web(object web) {
    for (struct page *p = pages; p != NULL; p = p->next) if (p->web == web) return p;
    return NULL;
}
static struct page *page_with_window(object window) {
    for (struct page *p = pages; p != NULL; p = p->next) if (p->window == window) return p;
    return NULL;
}

static signed char window_takes_keys(object self, selector cmd) {
    (void)self;
    (void)cmd;
    return 1;
}
static signed char window_is_main(object self, selector cmd) {
    (void)self;
    (void)cmd;
    return 0;
}

/* A press that brings a page the keys is for the page too: without this, macOS keeps the first from it. */
static signed char view_takes_first(object self, selector cmd, object event) {
    (void)self;
    (void)cmd;
    (void)event;
    return 1;
}

/* The keys for the clipboard and for undoing are the page's while it has the keys; the app's menu has actions of the
 * app under the same keys, and would take them. Other shortcuts go on to that menu. */
static signed char window_shortcut(object self, selector cmd, object event) {
    unsigned long held = SEND(unsigned long)(event, named("modifierFlags")) & 0x1E0000ul;
    const char *key = utf8(get(event, "charactersIgnoringModifiers"));
    const char *action = NULL;
    if (key != NULL && key[0] != 0 && key[1] == 0) {
        if (held == 0x100000ul) {
            switch (key[0]) {
            case 'c': action = "copy:"; break;
            case 'x': action = "cut:"; break;
            case 'v': action = "paste:"; break;
            case 'a': action = "selectAll:"; break;
            case 'z': action = "undo:"; break;
            default: break;
            }
        } else if (held == 0x120000ul && (key[0] == 'z' || key[0] == 'Z')) {
            action = "redo:";
        }
    }
    if (action != NULL && SEND(unsigned long)(event, named("type")) == 10) {
        struct page *p = page_with_window(self);
        if (p != NULL && p->undoes && (action[0] == 'u' || action[0] == 'r')) {
            /* The page's scripts first, as only they know what is drawn. A key that none of them took comes a second time:
             * it is then for the field that is typed in. */
            double when = SEND(double)(event, named("timestamp"));
            if (when != p->undone) {
                p->undone = when;
                SEND(void, object)(p->web, named("keyDown:"), event);
                return 1;
            }
        }
        object app = get(class_named("NSApplication"), "sharedApplication");
        if (SEND(signed char, selector, object, object)(app, named("sendAction:to:from:"), named(action), NULL, self)) {
            return 1;
        }
    }
    struct { object self, above; } super = {self, class_named("NSWindow")};
    return ((signed char (*)(void *, selector, object))send_super)(&super, cmd, event);
}

/* A key that a site's page left unused comes here at last. The app gets those that may be a shortcut; for others the
 * system does what it does, which is a sound. */
static void window_key(object self, selector cmd, object event) {
    struct page *p = page_with_window(self);
    unsigned long flags = SEND(unsigned long)(event, named("modifierFlags"));
    uint64_t held = (flags & 0x20000ul ? 1u : 0u) | (flags & 0x40000ul ? 2u : 0u) | (flags & 0x80000ul ? 4u : 0u) |
                    (flags & 0x100000ul ? 8u : 0u);
    const char *key = utf8(get(event, "charactersIgnoringModifiers"));
    const unsigned char *k = (const unsigned char *)key;
    const char *name = NULL;
    static const char *const functions[] = {"f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12"};
    char small[2] = {0, 0};
    if (k != NULL && k[0] == 0xEF && k[1] >= 0x9C && k[1] <= 0x9F) {
        /* AppKit's own signs for keys without one, from U+F700 on. */
        unsigned code = ((k[1] & 0x3Fu) << 6 | (k[2] & 0x3Fu)) - 0x700u;
        switch (code) {
        case 0x00: name = "up"; break;
        case 0x01: name = "down"; break;
        case 0x02: name = "left"; break;
        case 0x03: name = "right"; break;
        case 0x28: name = "delete"; break;
        case 0x29: name = "home"; break;
        case 0x2B: name = "end"; break;
        case 0x2C: name = "pageup"; break;
        case 0x2D: name = "pagedown"; break;
        case 0x27: case 0x46: name = "insert"; break; /* 0x46 is Help, which a keyboard with Insert sends for it */
        default: if (code >= 0x04 && code <= 0x0F) name = functions[code - 0x04]; break;
        }
    } else if (k != NULL && k[0] != 0) {
        switch (k[0]) {
        case 0x1B: name = "escape"; break;
        case 0x0D: case 0x03: name = "enter"; break;
        case 0x09: case 0x19: name = "tab"; break;
        case 0x7F: name = "backspace"; break;
        default:
            if (k[1] == 0 && k[0] > ' ') {
                small[0] = (char)(k[0] >= 'A' && k[0] <= 'Z' ? k[0] + 32 : k[0]);
                name = small;
            } else {
                name = key;
            }
        }
    }
    int alone = (held & ~1u) == 0 && !(name != NULL && (strcmp(name, "escape") == 0 || (name[0] == 'f' && name[1] != 0)));
    if (p != NULL && p->site && name != NULL && !alone) {
        tell(PAGE_KEY, p->number, held, name);
        return;
    }
    struct { object self, above; } super = {self, class_named("NSWindow")};
    ((void (*)(void *, selector, object))send_super)(&super, cmd, event);
}

static void keys_came(object self, selector cmd, object notice) {
    (void)self;
    (void)cmd;
    struct page *p = page_with_window(get(notice, "object"));
    if (p != NULL) tell(PAGE_KEYS, p->number, 0, "1");
}
static void keys_went(object self, selector cmd, object notice) {
    (void)self;
    (void)cmd;
    struct page *p = page_with_window(get(notice, "object"));
    if (p != NULL) tell(PAGE_KEYS, p->number, 0, "0");
}

static void message_came(object self, selector cmd, object controller, object message) {
    (void)self;
    (void)cmd;
    (void)controller;
    struct page *p = page_with_web(get(message, "webView"));
    object body = get(message, "body");
    if (p != NULL && is_a(body, "NSString")) tell(PAGE_MESSAGE, p->number, 0, utf8(body));
}

static object address_in(object request) { return get(get(request, "URL"), "absoluteString"); }

static void task_starts(object self, selector cmd, object web, object task) {
    (void)self;
    (void)cmd;
    struct page *p = page_with_web(web);
    struct wanted *one = p != NULL ? malloc(sizeof *one) : NULL;
    /* Without an answer the page only lacks what it asked for. */
    if (one == NULL) return;
    one->number = ++last_want;
    one->task = get(task, "retain");
    one->web = web;
    one->next = wants;
    wants = one;
    tell(PAGE_REQUEST, p->number, one->number, utf8(address_in(get(task, "request"))));
}
static void task_stops(object self, selector cmd, object web, object task) {
    (void)self;
    (void)cmd;
    (void)web;
    for (struct wanted **at = &wants; *at != NULL; at = &(*at)->next) {
        struct wanted *one = *at;
        if (one->task != task) continue;
        *at = one->next;
        do0(one->task, "release");
        free(one);
        return;
    }
}

struct block {
    void *isa;
    int32_t flags, reserved;
    void (*invoke)(void *, long);
};

static void page_decides(object self, selector cmd, object web, object action, struct block *answer) {
    (void)self;
    (void)cmd;
    const char *address = utf8(address_in(get(action, "request")));
    object frame = get(action, "targetFrame");
    struct page *p = page_with_web(web);
    int site = p != NULL && p->site;
    int whole = frame == NULL || SEND(signed char)(frame, named("isMainFrame"));
    if (address != NULL && SEND(signed char, selector)(action, named("respondsToSelector:"), named("shouldPerformDownload")) &&
        SEND(signed char)(action, named("shouldPerformDownload"))) {
        if (p != NULL) tell(PAGE_FILE, p->number, 0, address);
        answer->invoke(answer, 0);
        return;
    }
    /* What a frame within the page shows is the page's matter, and its policy's. */
    int allowed = address != NULL && ((site ? web_address(address) : own_address(address)) || !whole);
    if (!allowed && address != NULL && p != NULL) tell(PAGE_LINK, p->number, 0, address);
    answer->invoke(answer, allowed ? 1 : 0);
}
static void answer_decides(object self, selector cmd, object web, object reply, struct block *answer) {
    (void)self;
    (void)cmd;
    object response = get(reply, "response");
    int allowed = SEND(signed char)(reply, named("canShowMIMEType")) != 0;
    if (allowed && is_a(response, "NSHTTPURLResponse")) {
        const char *kind = utf8(get1(response, "valueForHTTPHeaderField:", text_of("Content-Disposition")));
        if (kind != NULL && strncasecmp(kind, "attachment", 10) == 0) allowed = 0;
    }
    if (!allowed) {
        struct page *p = page_with_web(web);
        const char *address = utf8(get(get(response, "URL"), "absoluteString"));
        if (p != NULL && address != NULL) tell(PAGE_FILE, p->number, 0, address);
    }
    answer->invoke(answer, allowed ? 1 : 0);
}
static void load_failed(object self, selector cmd, object web, object navigation, object error) {
    (void)self;
    (void)cmd;
    (void)navigation;
    struct page *p = page_with_web(web);
    long code = SEND(long)(error, named("code"));
    /* It was stopped, or another load came between; or it was refused above, and told. */
    if (p == NULL || !p->site || code == -999 || code == 102) return;
    /* macOS 27 names the address only as an NSURL, and earlier ones as a string too. */
    object about = get(error, "userInfo");
    const char *address = utf8(get(get1(about, "objectForKey:", text_of("NSErrorFailingURLKey")), "absoluteString"));
    if (address == NULL) address = utf8(get1(about, "objectForKey:", text_of("NSErrorFailingURLStringKey")));
    const char *why = utf8(get(error, "localizedDescription"));
    tell_failed(p->number, address != NULL ? address : "", why != NULL ? why : "");
}
static const char *const watched[] = {"title", "URL", "estimatedProgress", "loading", "canGoBack", "canGoForward"};
static void page_changed(object self, selector cmd, object path, object web, object change, void *context) {
    (void)self;
    (void)cmd;
    (void)change;
    (void)context;
    struct page *p = page_with_web(web);
    const char *what = utf8(path);
    if (p == NULL || what == NULL) return;
    if (strcmp(what, "title") == 0) {
        tell(PAGE_TITLE, p->number, 0, utf8(get(web, "title")));
    } else if (strcmp(what, "URL") == 0) {
        tell(PAGE_ADDRESS, p->number, 0, utf8(get(get(web, "URL"), "absoluteString")));
    } else {
        tell(PAGE_STATE, p->number,
             state_of(SEND(double)(web, named("estimatedProgress")), SEND(signed char)(web, named("isLoading")),
                      SEND(signed char)(web, named("canGoBack")), SEND(signed char)(web, named("canGoForward"))), NULL);
    }
}
/* A page that would open a window gets none. */
static object page_opens(object self, selector cmd, object web, object configuration, object action, object features) {
    (void)self;
    (void)cmd;
    (void)configuration;
    (void)features;
    const char *address = utf8(address_in(get(action, "request")));
    struct page *p = page_with_web(web);
    if (p != NULL && address != NULL && address[0] != 0 && !own_address(address)) {
        tell(p->site && web_address(address) ? PAGE_WINDOW : PAGE_LINK, p->number, 0, address);
    }
    return NULL;
}
static void page_ended(object self, selector cmd, object web) {
    (void)self;
    (void)cmd;
    struct page *p = page_with_web(web);
    if (p != NULL) tell(PAGE_GONE, p->number, 0, NULL);
}

static int methods(object made, const char *const names[], void (*const codes[])(void), const char *const types[],
                   size_t count) {
    for (size_t i = 0; i < count; i++) if (!class_method(made, named(names[i]), codes[i], types[i])) return 0;
    return 1;
}

static int keeps;
void ceeui_page_keep(const char *folder) {
    (void)folder;
    keeps = 1;
}

/* What the user set for this app goes before this. */
void ceeui_page_plain(void) {
    if (page_helper == NULL) return;
    object pool = get(class_named("NSAutoreleasePool"), "new");
    object table = get(class_named("NSMutableDictionary"), "dictionary");
    object no = SEND(object, signed char)(class_named("NSNumber"), named("numberWithBool:"), 0);
    static const char *const all[] = {"WebAutomaticSpellingCorrectionEnabled", "WebAutomaticQuoteSubstitutionEnabled",
                                      "WebAutomaticDashSubstitutionEnabled", "WebAutomaticTextReplacementEnabled"};
    for (int i = 0; i < 4; i++) do2(table, "setObject:forKey:", no, text_of(all[i]));
    do1(get(class_named("NSUserDefaults"), "standardUserDefaults"), "registerDefaults:", table);
    do0(pool, "drain");
}

int32_t ceeui_page_start(void) {
    if (page_helper != NULL) return ++news_waiters;
    if (dlopen("/System/Library/Frameworks/AppKit.framework/AppKit", RTLD_LAZY) == NULL ||
        dlopen("/System/Library/Frameworks/WebKit.framework/WebKit", RTLD_LAZY) == NULL ||
        dlopen("/System/Library/Frameworks/QuartzCore.framework/QuartzCore", RTLD_LAZY) == NULL) return 0;
    class_named = (object (*)(const char *))dlsym(RTLD_DEFAULT, "objc_getClass");
    named = (selector (*)(const char *))dlsym(RTLD_DEFAULT, "sel_registerName");
    class_pair = (object (*)(object, const char *, size_t))dlsym(RTLD_DEFAULT, "objc_allocateClassPair");
    class_done = (void (*)(object))dlsym(RTLD_DEFAULT, "objc_registerClassPair");
    class_method = (signed char (*)(object, selector, void (*)(void), const char *))dlsym(RTLD_DEFAULT, "class_addMethod");
    send = dlsym(RTLD_DEFAULT, "objc_msgSend");
    send_super = dlsym(RTLD_DEFAULT, "objc_msgSendSuper");
    path_new = (object (*)(void))dlsym(RTLD_DEFAULT, "CGPathCreateMutable");
    path_box = (void (*)(object, const void *, rect))dlsym(RTLD_DEFAULT, "CGPathAddRect");
    path_drop = (void (*)(object))dlsym(RTLD_DEFAULT, "CGPathRelease");
    if (path_new == NULL || path_box == NULL || path_drop == NULL || class_named == NULL || named == NULL || class_pair == NULL || class_done == NULL || class_method == NULL ||
        send == NULL || send_super == NULL) return 0;
#if defined(__x86_64__)
    send_rect = dlsym(RTLD_DEFAULT, "objc_msgSend_stret");
    if (send_rect == NULL) return 0;
#endif
    if (class_named("WKWebView") == NULL || class_named("NSHTTPURLResponse") == NULL) return 0;

    object window = class_pair(class_named("NSWindow"), "CeeUIPageWindow", 0);
    object view = class_pair(class_named("WKWebView"), "CeeUIPageView", 0);
    object helper = class_pair(class_named("NSObject"), "CeeUIPageHelper", 0);
    if (window == NULL || view == NULL || helper == NULL) return 0;
    static const char *const of_window[] = {"canBecomeKeyWindow", "canBecomeMainWindow", "performKeyEquivalent:",
                                            "keyDown:"};
    static void (*const do_window[])(void) = {(void (*)(void))window_takes_keys, (void (*)(void))window_is_main,
                                              (void (*)(void))window_shortcut, (void (*)(void))window_key};
    static const char *const as_window[] = {"c@:", "c@:", "c@:@", "v@:@"};
    static const char *const of_view[] = {"acceptsFirstMouse:"};
    static void (*const do_view[])(void) = {(void (*)(void))view_takes_first};
    static const char *const as_view[] = {"c@:@"};
    static const char *const of_helper[] = {
        "windowDidBecomeKey:", "windowDidResignKey:", "userContentController:didReceiveScriptMessage:",
        "webView:startURLSchemeTask:", "webView:stopURLSchemeTask:",
        "webView:decidePolicyForNavigationAction:decisionHandler:",
        "webView:createWebViewWithConfiguration:forNavigationAction:windowFeatures:",
        "webViewWebContentProcessDidTerminate:", "webView:decidePolicyForNavigationResponse:decisionHandler:",
        "webView:didFailProvisionalNavigation:withError:", "webView:didFailNavigation:withError:",
        "observeValueForKeyPath:ofObject:change:context:"};
    static void (*const do_helper[])(void) = {
        (void (*)(void))keys_came, (void (*)(void))keys_went, (void (*)(void))message_came,
        (void (*)(void))task_starts, (void (*)(void))task_stops, (void (*)(void))page_decides,
        (void (*)(void))page_opens, (void (*)(void))page_ended, (void (*)(void))answer_decides,
        (void (*)(void))load_failed, (void (*)(void))load_failed, (void (*)(void))page_changed};
    static const char *const as_helper[] = {"v@:@", "v@:@", "v@:@@", "v@:@@", "v@:@@", "v@:@@@?", "@@:@@@@", "v@:@",
                                             "v@:@@@?", "v@:@@@", "v@:@@@", "v@:@@@^v"};
    if (!methods(window, of_window, do_window, as_window, 4) || !methods(view, of_view, do_view, as_view, 1) ||
        !methods(helper, of_helper, do_helper, as_helper, 12)) {
        return 0;
    }
    class_done(window);
    class_done(view);
    class_done(helper);
    page_window_class = window;
    page_view_class = view;
    page_helper = get(get(helper, "alloc"), "init");
    return page_helper != NULL ? ++news_waiters : 0;
}

/* Every function that may run outside of the system's own event handling has a pool for what the system makes. */
static object pool_new(void) { return get(class_named("NSAutoreleasePool"), "new"); }

uint32_t ceeui_page_open(uint64_t window, uint64_t view, const char *script, uint32_t flags) {
    struct page *p = calloc(1, sizeof *p);
    if (p == NULL) return 0;
    object pool = pool_new();
    p->number = ++last_page;
    p->parent = (object)(uintptr_t)window;
    p->view = (object)(uintptr_t)view;
    p->frame = (rect){{0, 0}, {100, 100}};
    object setup = get(get(class_named("WKWebViewConfiguration"), "alloc"), "init");
    p->site = (flags & PAGE_SITE) != 0;
    if (!p->site || !(flags & PAGE_KEEPS) || !keeps) {
        /* What pages keep, as cookies, ends with them. */
        do1(setup, "setWebsiteDataStore:", get(class_named("WKWebsiteDataStore"), "nonPersistentDataStore"));
    }
    if (p->site) {
        /* Only a press opens a window. */
        set_flag(get(setup, "preferences"), "setJavaScriptCanOpenWindowsAutomatically:", 0);
    } else {
        do2(setup, "setURLSchemeHandler:forURLScheme:", page_helper, text_of(PAGE_SCHEME));
        object content = get(setup, "userContentController");
        do2(content, "addScriptMessageHandler:name:", page_helper, text_of("ceeui"));
        object first = SEND(object, object, long, signed char)(
            get(class_named("WKUserScript"), "alloc"), named("initWithSource:injectionTime:forMainFrameOnly:"),
            text_of(script), 0 /* at the document's start */, 1);
        do1(content, "addUserScript:", first);
        do0(first, "release");
    }
    p->web = SEND(object, rect, object)(get(page_view_class, "alloc"), named("initWithFrame:configuration:"),
                                        p->frame, setup);
    do0(setup, "release");
    p->window = SEND(object, rect, unsigned long, unsigned long, signed char)(
        get(page_window_class, "alloc"), named("initWithContentRect:styleMask:backing:defer:"), p->frame,
        0ul /* no border */, 2ul /* buffered */, 0);
    if (p->web == NULL || p->window == NULL) {
        if (p->web != NULL) do0(p->web, "release");
        if (p->window != NULL) do0(p->window, "release");
        free(p);
        do0(pool, "drain");
        return 0;
    }
    do1(p->web, "setNavigationDelegate:", page_helper);
    do1(p->web, "setUIDelegate:", page_helper);
    set_flag(p->window, "setReleasedWhenClosed:", 0);
    set_flag(p->window, "setHasShadow:", 0);
    /* So that the holes are ones: the system passes the pointer through what is wholly clear. */
    set_flag(p->window, "setOpaque:", 0);
    do1(p->window, "setBackgroundColor:", get(class_named("NSColor"), "clearColor"));
    set_flag(p->web, "setWantsLayer:", 1);
    SEND(void, unsigned long)(p->window, named("setCollectionBehavior:"), 256ul /* goes with one in full screen */);
    do1(p->window, "setContentView:", p->web);
    do1(p->window, "setDelegate:", page_helper);
    do1(p->window, "makeFirstResponder:", p->web);
    p->next = pages;
    pages = p;
    if (p->site) {
        set_flag(p->web, "setAllowsBackForwardNavigationGestures:", 1);
        for (size_t i = 0; i < sizeof watched / sizeof *watched; i++) {
            SEND(void, object, object, unsigned long, void *)(
                p->web, named("addObserver:forKeyPath:options:context:"), page_helper, text_of(watched[i]), 0ul, NULL);
        }
    }
    do0(pool, "drain");
    return p->number;
}

static rect on_screen(struct page *p, rect within) {
#if defined(__x86_64__)
    rect (*convert)(object, selector, rect, object) = (rect (*)(object, selector, rect, object))send_rect;
    rect (*place)(object, selector, rect) = (rect (*)(object, selector, rect))send_rect;
    rect (*bounds)(object, selector) = (rect (*)(object, selector))send_rect;
#else
    rect (*convert)(object, selector, rect, object) = (rect (*)(object, selector, rect, object))send;
    rect (*place)(object, selector, rect) = (rect (*)(object, selector, rect))send;
    rect (*bounds)(object, selector) = (rect (*)(object, selector))send;
#endif
    /* The view counts from its bottom, unless it is flipped. */
    if (!SEND(signed char)(p->view, named("isFlipped"))) {
        within.origin.y = bounds(p->view, named("bounds")).extent.height - within.origin.y - within.extent.height;
    }
    return place(p->parent, named("convertRectToScreen:"), convert(p->view, named("convertRect:toView:"), within, NULL));
}

/* The holes do not overlap: what two of them had would be the page's again. */
static void cut(struct page *p, const double *box, const double *holes, size_t count) {
    object layer = get(p->web, "layer");
    if (count == 0) {
        do1(layer, "setMask:", NULL);
        return;
    }
    object path = path_new();
    double high = box[3];
    path_box(path, NULL, (rect){{0, 0}, {box[2], high}});
    int down = SEND(signed char)(layer, named("isGeometryFlipped"));
    for (size_t i = 0; i < count; i++) {
        const double *hole = holes + 4 * i;
        double top = hole[1] - box[1];
        path_box(path, NULL, (rect){{hole[0] - box[0], down ? top : high - top - hole[3]}, {hole[2], hole[3]}});
    }
    object mask = get(class_named("CAShapeLayer"), "layer");
    do1(mask, "setPath:", path);
    do1(mask, "setFillRule:", text_of("even-odd"));
    do1(layer, "setMask:", mask);
    path_drop(path);
}

void ceeui_page_place(uint32_t number, const double *box, double scale, int32_t shown, const double *holes, size_t count) {
    (void)scale;
    struct page *p = page_of(number);
    if (p == NULL) return;
    object pool = pool_new();
    if (shown) {
        rect to = on_screen(p, (rect){{box[0], box[1]}, {box[2], box[3]}});
        if (!p->shown || memcmp(&to, &p->frame, sizeof to) != 0) {
            p->frame = to;
            SEND(void, rect, signed char)(p->window, named("setFrame:display:"), to, 1);
        }
        cut(p, box, holes, count);
        if (!p->shown) SEND(void, object, long)(p->parent, named("addChildWindow:ordered:"), p->window, 1 /* above */);
    } else if (p->shown) {
        signed char had = SEND(signed char)(p->window, named("isKeyWindow"));
        do1(p->parent, "removeChildWindow:", p->window);
        do1(p->window, "orderOut:", NULL);
        if (had) do0(p->parent, "makeKeyWindow");
    }
    p->shown = shown != 0;
    do0(pool, "drain");
}

void ceeui_page_zoom(uint32_t number, double zoom) {
    struct page *p = page_of(number);
    if (p == NULL || !SEND(signed char, selector)(p->web, named("respondsToSelector:"), named("setPageZoom:"))) return;
    SEND(void, double)(p->web, named("setPageZoom:"), zoom);
}

void ceeui_page_go(uint32_t number, const char *address) {
    struct page *p = page_of(number);
    if (p == NULL) return;
    object pool = pool_new();
    object url = get1(class_named("NSURL"), "URLWithString:", text_of(address));
    if (url != NULL) (void)get1(p->web, "loadRequest:", get1(class_named("NSURLRequest"), "requestWithURL:", url));
    do0(pool, "drain");
}

void ceeui_page_do(uint32_t number, int32_t what) {
    struct page *p = page_of(number);
    if (p == NULL) return;
    object pool = pool_new();
    switch (what) {
    case PAGE_BACK: (void)get(p->web, "goBack"); break;
    case PAGE_FORWARD: (void)get(p->web, "goForward"); break;
    case PAGE_RELOAD: (void)get(p->web, "reload"); break;
    case PAGE_STOP: do0(p->web, "stopLoading"); break;
    default: break;
    }
    do0(pool, "drain");
}

void ceeui_page_run(uint32_t number, const char *script) {
    struct page *p = page_of(number);
    if (p == NULL) return;
    object pool = pool_new();
    do2(p->web, "evaluateJavaScript:completionHandler:", text_of(script), NULL);
    do0(pool, "drain");
}

void ceeui_page_give(uint64_t request, int32_t status, const char *type, const char *headers, const uint8_t *bytes,
               size_t length) {
    struct wanted **at = &wants;
    while (*at != NULL && (*at)->number != request) at = &(*at)->next;
    struct wanted *one = *at;
    if (one == NULL) return;
    *at = one->next;
    object pool = pool_new();
    object fields = get(class_named("NSMutableDictionary"), "dictionary");
    do2(fields, "setObject:forKey:", text_of(type), text_of("Content-Type"));
    do2(fields, "setObject:forKey:",
        get(SEND(object, unsigned long)(class_named("NSNumber"), named("numberWithUnsignedLong:"), length), "stringValue"),
        text_of("Content-Length"));
    for (const char *line = headers; *line != 0;) {
        size_t whole = strcspn(line, "\n");
        const char *colon = memchr(line, ':', whole);
        if (colon != NULL && colon + 2 <= line + whole) {
            char *name = strndup(line, (size_t)(colon - line)), *value = strndup(colon + 2, (size_t)(line + whole - colon - 2));
            if (name != NULL && value != NULL) do2(fields, "setObject:forKey:", text_of(value), text_of(name));
            free(name);
            free(value);
        }
        line += whole + (line[whole] == '\n');
    }
    object answer = SEND(object, object, long, object, object)(
        get(class_named("NSHTTPURLResponse"), "alloc"), named("initWithURL:statusCode:HTTPVersion:headerFields:"),
        get(get(one->task, "request"), "URL"), (long)status, text_of("HTTP/1.1"), fields);
    object data = SEND(object, const void *, unsigned long)(class_named("NSData"), named("dataWithBytes:length:"), bytes,
                                                            length);
    do1(one->task, "didReceiveResponse:", answer);
    if (length > 0) do1(one->task, "didReceiveData:", data);
    do0(one->task, "didFinish");
    do0(answer, "release");
    do0(one->task, "release");
    free(one);
    do0(pool, "drain");
}

void ceeui_page_focus(uint32_t number, int32_t on) {
    struct page *p = page_of(number);
    if (p == NULL || !p->shown) return;
    /* Without a pool the window and its page would stay in one that is never emptied, also once they are closed. */
    object pool = pool_new();
    if (on) {
        do0(p->window, "makeKeyWindow");
        do1(p->window, "makeFirstResponder:", p->web);
    } else if (SEND(signed char)(p->window, named("isKeyWindow"))) {
        do0(p->parent, "makeKeyWindow");
    }
    do0(pool, "drain");
}

void ceeui_page_undoes(uint32_t number) {
    struct page *p = page_of(number);
    if (p != NULL) p->undoes = 1;
}

uint32_t ceeui_page_stands(uint32_t number) {
    struct page *p = page_of(number);
    if (p == NULL) return 0;
    int used = SEND(signed char)(p->window, named("isKeyWindow")) || SEND(signed char)(p->parent, named("isKeyWindow"));
    /* NSWindowOcclusionStateVisible */
    unsigned long own = SEND(unsigned long)(p->window, named("occlusionState")) & 2ul;
    unsigned long app = SEND(unsigned long)(p->parent, named("occlusionState")) & 2ul;
    return (used ? 1u : 0u) | (own != 0 ? 2u : 0u) | (app != 0 ? 4u : 0u);
}

int32_t ceeui_page_undo(uint32_t number, int32_t again) {
    struct page *p = page_of(number);
    if (p == NULL) return 0;
    object pool = get(get(class_named("NSAutoreleasePool"), "alloc"), "init");
    double now = SEND(double)(get(class_named("NSProcessInfo"), "processInfo"), named("systemUptime"));
    /* A press of Command and Z, with Shift to do it again; 6 is that key's number on every keyboard. */
    object event = SEND(object, unsigned long, point, unsigned long, double, long, object, object, object, signed char,
                        unsigned short)(
        class_named("NSEvent"),
        named("keyEventWithType:location:modifierFlags:timestamp:windowNumber:context:characters:"
              "charactersIgnoringModifiers:isARepeat:keyCode:"),
        10, (point){0, 0}, again ? 0x120000ul : 0x100000ul, now, SEND(long)(p->window, named("windowNumber")), NULL,
        text_of(again ? "Z" : "z"), text_of(again ? "Z" : "z"), 0, 6);
    if (event != NULL) {
        p->undone = now;
        SEND(void, object)(p->web, named("keyDown:"), event);
    }
    do0(pool, "drain");
    return event != NULL;
}

void ceeui_page_close(uint32_t number) {
    struct page **at = &pages;
    while (*at != NULL && (*at)->number != number) at = &(*at)->next;
    struct page *p = *at;
    if (p == NULL) return;
    object pool = pool_new();
    ceeui_page_place(number, NULL, 1, 0, NULL, 0);
    *at = p->next;
    do0(p->web, "stopLoading");
    for (struct wanted **want = &wants; *want != NULL;) {
        struct wanted *one = *want;
        if (one->web != p->web) {
            want = &one->next;
            continue;
        }
        *want = one->next;
        do0(one->task, "release");
        free(one);
    }
    if (p->site) {
        for (size_t i = 0; i < sizeof watched / sizeof *watched; i++) {
            do2(p->web, "removeObserver:forKeyPath:", page_helper, text_of(watched[i]));
        }
    }
    do1(p->web, "setNavigationDelegate:", NULL);
    do1(p->web, "setUIDelegate:", NULL);
    /* It keeps its handler, and so the page would keep itself. */
    object content = get(get(p->web, "configuration"), "userContentController");
    if (!p->site) do1(content, "removeScriptMessageHandlerForName:", text_of("ceeui"));
    do1(p->window, "setDelegate:", NULL);
    do1(p->window, "setContentView:", NULL);
    do0(p->window, "close");
    do0(p->window, "release");
    do0(p->web, "release");
    free(p);
    do0(pool, "drain");
}

#elif defined(__linux__)
/* ---- Linux -------------------------------------------------------------------------------------------------------- */

/* GTK has a thread of its own, which alone calls it; the functions above leave jobs for it. The page's window is put
 * into the app's with X11, by GTK's connection. */

#define PULL(library, name) (*(void **)&name = dlsym(library, #name), name != NULL)

static int (*gtk_init_check)(int *, char ***);
static void (*gtk_main)(void);
static void *(*gtk_window_new)(int);
static void (*gtk_container_add)(void *, void *);
static void (*gtk_widget_show)(void *);
static void (*gtk_widget_hide)(void *);
static void (*gtk_widget_realize)(void *);
static void (*gtk_widget_destroy)(void *);
static void (*gtk_widget_grab_focus)(void *);
static void (*gtk_widget_queue_draw)(void *);
static void *(*gtk_widget_get_window)(void *);
static void (*gtk_window_resize)(void *, int, int);
static void (*gdk_set_allowed_backends)(const char *);
static void *(*gdk_window_get_display)(void *);
static void *(*gdk_x11_display_get_xdisplay)(void *);
static unsigned long (*gdk_x11_window_get_xid)(void *);
static void (*gdk_window_move_resize)(void *, int, int, int, int);
static int (*gdk_window_get_events)(void *);
static void (*gdk_window_set_events)(void *, int);
static void (*gdk_error_trap_push)(void);
static int (*gdk_error_trap_pop)(void);
static unsigned int (*g_idle_add)(int (*)(void *), void *);
static unsigned long (*g_signal_connect_data)(void *, const char *, void (*)(void), void *, void *, int);
static void *(*g_object_ref)(void *);
static void (*g_object_unref)(void *);
static void (*g_free)(void *);
static void *(*g_memdup2)(const void *, size_t);
static void *(*g_memory_input_stream_new_from_data)(const void *, ptrdiff_t, void (*)(void *));
static int (*XReparentWindow)(void *, unsigned long, unsigned long, int, int);
static int (*XGetInputFocus)(void *, unsigned long *, int *);
static int (*XSetInputFocus)(void *, unsigned long, int, unsigned long);
static int (*XFlush)(void *);
static void (*XShapeCombineRectangles)(void *, unsigned long, int, int, int, void *, int, int, int);
static void *(*webkit_web_context_new_ephemeral)(void);
static void (*webkit_web_context_register_uri_scheme)(void *, const char *, void (*)(void *, void *), void *,
                                                      void (*)(void *));
static void *(*webkit_web_context_get_security_manager)(void *);
static void (*webkit_security_manager_register_uri_scheme_as_secure)(void *, const char *);
static void *(*webkit_web_view_new_with_context)(void *);
static void *(*webkit_web_view_get_user_content_manager)(void *);
static int (*webkit_user_content_manager_register_script_message_handler)(void *, const char *);
static void *(*webkit_user_script_new)(const char *, int, int, const char *const *, const char *const *);
static void (*webkit_user_content_manager_add_script)(void *, void *);
static void (*webkit_web_view_load_uri)(void *, const char *);
static void (*webkit_web_view_evaluate_javascript)(void *, const char *, ptrdiff_t, const char *, const char *, void *,
                                                   void *, void *);
static void *(*webkit_javascript_result_get_js_value)(void *);
static char *(*jsc_value_to_string)(void *);
static const char *(*webkit_uri_scheme_request_get_uri)(void *);
static void *(*webkit_uri_scheme_request_get_web_view)(void *);
static void *(*webkit_uri_scheme_response_new)(void *, ptrdiff_t);
static void (*webkit_uri_scheme_response_set_status)(void *, unsigned int, const char *);
static void (*webkit_uri_scheme_response_set_content_type)(void *, const char *);
static void (*webkit_uri_scheme_response_set_http_headers)(void *, void *);
static void (*webkit_uri_scheme_request_finish_with_response)(void *, void *);
static void *(*soup_message_headers_new)(int);
static void (*soup_message_headers_append)(void *, const char *, const char *);
static void *(*webkit_navigation_policy_decision_get_navigation_action)(void *);
static void *(*webkit_navigation_action_get_request)(void *);
static int (*webkit_navigation_action_is_user_gesture)(void *);
static const char *(*webkit_uri_request_get_uri)(void *);
static void (*webkit_policy_decision_use)(void *);
static void (*webkit_policy_decision_ignore)(void *);
static void *(*webkit_response_policy_decision_get_response)(void *);
static int (*webkit_response_policy_decision_is_mime_type_supported)(void *);
static void *(*webkit_uri_response_get_http_headers)(void *);
static const char *(*webkit_uri_response_get_uri)(void *);
static const char *(*soup_message_headers_get_one)(void *, const char *);
static void *(*webkit_website_data_manager_new)(const char *, ...);
static void *(*webkit_web_context_new_with_website_data_manager)(void *);
static void *(*webkit_web_context_get_cookie_manager)(void *);
static void (*webkit_cookie_manager_set_persistent_storage)(void *, const char *, int);
static void (*webkit_web_view_go_back)(void *);
static void (*webkit_web_view_go_forward)(void *);
static void (*webkit_web_view_reload)(void *);
static void (*webkit_web_view_stop_loading)(void *);
static void (*webkit_web_view_set_zoom_level)(void *, double);
static int (*webkit_web_view_can_go_back)(void *);
static int (*webkit_web_view_can_go_forward)(void *);
static int (*webkit_web_view_is_loading)(void *);
static double (*webkit_web_view_get_estimated_load_progress)(void *);
static const char *(*webkit_web_view_get_title)(void *);
static const char *(*webkit_web_view_get_uri)(void *);
static void *(*webkit_download_get_web_view)(void *);
static void *(*webkit_download_get_request)(void *);
static void (*webkit_download_cancel)(void *);
static unsigned int (*webkit_network_error_quark)(void);
static unsigned int (*webkit_policy_error_quark)(void);
static int (*gdk_event_get_keyval)(const void *, unsigned int *);
static int (*gdk_event_get_state)(const void *, unsigned int *);
static unsigned int (*gdk_keyval_to_lower)(unsigned int);
static unsigned int (*gdk_keyval_to_unicode)(unsigned int);
static int (*g_unichar_to_utf8)(unsigned int, char *);

struct page {
    struct page *next;
    uint32_t number;
    unsigned long parent;
    void *display;
    void *window, *web;
    int shown, site;
    /* Where it was last put. */
    uint8_t *place;
    size_t length;
};
struct wanted {
    struct wanted *next;
    uint64_t number;
    void *request;
};

/* Only GTK's thread touches these. */
static struct page *pages;
static struct wanted *wants;
static uint64_t last_want;
/* The own pages' context, and the sites': one that keeps nothing, and one that keeps what they store. */
static void *context, *passing, *keeping;
static char *kept_folder;

enum deed { KEEP, OPEN, PLACE, ZOOM, GO, DO, RUN, GIVE, FOCUS, CLOSE };
struct job {
    enum deed deed;
    uint32_t page;
    uint64_t number;
    int32_t flag;
    char *text, *more;
    uint8_t *bytes;
    size_t length;
};

static struct page *page_of(uint32_t number) {
    for (struct page *p = pages; p != NULL; p = p->next) if (p->number == number) return p;
    return NULL;
}

static void request_came(void *request, void *data) {
    (void)data;
    void *web = webkit_uri_scheme_request_get_web_view(request);
    struct page *p = pages;
    while (p != NULL && p->web != web) p = p->next;
    struct wanted *one = p != NULL ? malloc(sizeof *one) : NULL;
    if (one == NULL) return;
    one->number = ++last_want;
    one->request = g_object_ref(request);
    one->next = wants;
    wants = one;
    tell(PAGE_REQUEST, p->number, one->number, webkit_uri_scheme_request_get_uri(request));
}

static void message_came(void *manager, void *result, void *data) {
    (void)manager;
    char *text = jsc_value_to_string(webkit_javascript_result_get_js_value(result));
    if (text != NULL) tell(PAGE_MESSAGE, (uint32_t)(uintptr_t)data, 0, text);
    g_free(text);
}

static int page_decides(void *web, void *decision, int type, void *data) {
    (void)web;
    uint32_t number = (uint32_t)(uintptr_t)data;
    if (type == 2) {
        /* What to do with an answer. */
        void *response = webkit_response_policy_decision_get_response(decision);
        void *headers = webkit_uri_response_get_http_headers(response);
        const char *kind = headers != NULL ? soup_message_headers_get_one(headers, "Content-Disposition") : NULL;
        if (webkit_response_policy_decision_is_mime_type_supported(decision) &&
            !(kind != NULL && strncasecmp(kind, "attachment", 10) == 0)) return 0;
        const char *address = webkit_uri_response_get_uri(response);
        if (address != NULL) tell(PAGE_FILE, number, 0, address);
        webkit_policy_decision_ignore(decision);
        return 1;
    }
    if (type > 2) return 0;
    struct page *p = page_of(number);
    int site = p != NULL && p->site;
    void *action = webkit_navigation_policy_decision_get_navigation_action(decision);
    const char *address = webkit_uri_request_get_uri(webkit_navigation_action_get_request(action));
    /* Which frame it is for is not told; one that a page fills itself needs nobody's click. */
    int allowed = type == 0 && address != NULL &&
                  (site ? web_address(address)
                        : own_address(address) || !webkit_navigation_action_is_user_gesture(action));
    if (allowed) {
        webkit_policy_decision_use(decision);
        return 1;
    }
    if (address != NULL && !own_address(address)) {
        tell(site && web_address(address) ? PAGE_WINDOW : PAGE_LINK, number, 0, address);
    }
    webkit_policy_decision_ignore(decision);
    return 1;
}

static void download_starts(void *from, void *download, void *data) {
    (void)from;
    (void)data;
    /* By itself it would go to the user's folder for downloads. */
    void *web = webkit_download_get_web_view(download);
    const char *address = webkit_uri_request_get_uri(webkit_download_get_request(download));
    for (struct page *p = pages; p != NULL; p = p->next) {
        if (web != NULL && p->web == web && address != NULL) tell(PAGE_FILE, p->number, 0, address);
    }
    webkit_download_cancel(download);
}

static void title_changed(void *web, void *what, void *data) {
    (void)what;
    tell(PAGE_TITLE, (uint32_t)(uintptr_t)data, 0, webkit_web_view_get_title(web));
}
static void state_changed(void *web, void *what, void *data) {
    (void)what;
    tell(PAGE_STATE, (uint32_t)(uintptr_t)data,
         state_of(webkit_web_view_get_estimated_load_progress(web), webkit_web_view_is_loading(web),
                  webkit_web_view_can_go_back(web), webkit_web_view_can_go_forward(web)), NULL);
}
static void address_changed(void *web, void *what, void *data) {
    tell(PAGE_ADDRESS, (uint32_t)(uintptr_t)data, 0, webkit_web_view_get_uri(web));
    state_changed(web, what, data);
}
struct error {
    unsigned int domain;
    int code;
    char *message;
};
static int load_failed(void *web, int when, const char *address, struct error *error, void *data) {
    (void)web;
    (void)when;
    /* It was stopped, or another load came between; or it was refused above, and told. */
    if ((error->domain == webkit_network_error_quark() && error->code == 302) ||
        (error->domain == webkit_policy_error_quark() && error->code == 102)) return 1;
    tell_failed((uint32_t)(uintptr_t)data, address, error->message);
    /* Not WebKitGTK's own page for it: macOS has none, so the app shows it. */
    return 1;
}

/* WebKit sends the page's window each key that the page left unused once more. */
static int key_left(void *window, void *event, void *data) {
    (void)window;
    unsigned int key = 0, state = 0;
    if (!gdk_event_get_keyval(event, &key) || !gdk_event_get_state(event, &state)) return 0;
    uint64_t held = (state & 1u ? 1u : 0u) | (state & 4u ? 2u : 0u) | (state & 8u ? 4u : 0u) | (state & 64u ? 8u : 0u);
    static const struct { unsigned int key; const char *name; } known[] = {
        {0xFF1B, "escape"}, {0xFF0D, "enter"}, {0xFF8D, "enter"}, {0xFF09, "tab"}, {0xFE20, "tab"}, {0xFF08, "backspace"},
        {0xFFFF, "delete"}, {0xFF50, "home"}, {0xFF51, "left"}, {0xFF52, "up"}, {0xFF53, "right"}, {0xFF54, "down"},
        {0xFF55, "pageup"}, {0xFF56, "pagedown"}, {0xFF57, "end"}, {0xFF63, "insert"},
        {0xFFBE, "f1"}, {0xFFBF, "f2"}, {0xFFC0, "f3"},
        {0xFFC1, "f4"}, {0xFFC2, "f5"}, {0xFFC3, "f6"}, {0xFFC4, "f7"}, {0xFFC5, "f8"}, {0xFFC6, "f9"}, {0xFFC7, "f10"},
        {0xFFC8, "f11"}, {0xFFC9, "f12"}};
    char sign[8] = {0};
    const char *name = NULL;
    for (size_t i = 0; i < sizeof known / sizeof *known; i++) if (known[i].key == key) name = known[i].name;
    int alone = (held & ~1u) == 0 && !(name != NULL && (key == 0xFF1B || key >= 0xFFBE) && key != 0xFFFF);
    if (name == NULL) {
        unsigned int letter = gdk_keyval_to_unicode(gdk_keyval_to_lower(key));
        if (letter <= ' ') return 0;
        g_unichar_to_utf8(letter, sign);
        name = sign;
    }
    if (alone) return 0;
    tell(PAGE_KEY, (uint32_t)(uintptr_t)data, held, name);
    return 1;
}

static void page_ended(void *web, int reason, void *data) {
    (void)web;
    (void)reason;
    tell(PAGE_GONE, (uint32_t)(uintptr_t)data, 0, NULL);
}

/* X11 gives the keys of the window that has them to one within it that the pointer is over, if that wants keys. So the
 * page's windows want them only while they are the page's. */
static void want_keys(struct page *p, int on) {
    void *both[] = {gtk_widget_get_window(p->window), gtk_widget_get_window(p->web)};
    int keys = 1 << 10 | 1 << 11; /* pressed and released */
    for (int i = 0; i < 2; i++) {
        int events = gdk_window_get_events(both[i]);
        gdk_window_set_events(both[i], on ? events | keys : events & ~keys);
    }
}
static void take_keys(struct page *p) {
    want_keys(p, 1);
    /* GTK would say so also when only the pointer comes over the page. */
    tell(PAGE_KEYS, p->number, 0, "1");
    XSetInputFocus(p->display, gdk_x11_window_get_xid(gtk_widget_get_window(p->window)), 2 /* then its parent */, 0);
    XFlush(p->display);
}
static void leave_keys(struct page *p) {
    want_keys(p, 0);
    XSetInputFocus(p->display, p->parent, 2, 0);
    XFlush(p->display);
}
/* No window manager knows the page's window, so a press has to bring it the keys. */
static int pressed(void *web, void *event, void *data) {
    (void)event;
    struct page *p = page_of((uint32_t)(uintptr_t)data);
    if (p != NULL) {
        take_keys(p);
        gtk_widget_grab_focus(web);
    }
    return 0;
}
static int keys_went(void *web, void *event, void *data) {
    (void)web;
    (void)event;
    struct page *p = page_of((uint32_t)(uintptr_t)data);
    if (p == NULL) return 0;
    /* GTK says it also when only the pointer left the page. */
    unsigned long now = 0;
    int then = 0;
    XGetInputFocus(p->display, &now, &then);
    if (now != gdk_x11_window_get_xid(gtk_widget_get_window(p->window))) tell(PAGE_KEYS, p->number, 0, "0");
    return 0;
}

static void do_keep(struct job *job) {
    if (kept_folder != NULL) return;
    kept_folder = job->text;
    job->text = NULL;
}

/* The context of a site's page, made for the first of them. */
static void *site_context(int32_t keeps) {
    if (keeps && kept_folder != NULL) {
        if (keeping != NULL) return keeping;
        size_t length = strlen(kept_folder);
        char *cookies = malloc(length + 16), *cache = malloc(length + 16);
        if (cookies != NULL && cache != NULL) {
            memcpy(cookies, kept_folder, length);
            memcpy(cookies + length, "/cookies.sqlite", 16);
            memcpy(cache, kept_folder, length);
            memcpy(cache + length, "/cache", 7);
            void *manager = webkit_website_data_manager_new("base-data-directory", kept_folder, "base-cache-directory",
                                                            cache, (char *)NULL);
            keeping = webkit_web_context_new_with_website_data_manager(manager);
            webkit_cookie_manager_set_persistent_storage(webkit_web_context_get_cookie_manager(keeping), cookies,
                                                         1 /* SQLite */);
            g_signal_connect_data(keeping, "download-started", (void (*)(void))download_starts, NULL, NULL, 0);
        }
        free(cookies);
        free(cache);
        if (keeping != NULL) return keeping;
    }
    if (passing == NULL) {
        passing = webkit_web_context_new_ephemeral();
        g_signal_connect_data(passing, "download-started", (void (*)(void))download_starts, NULL, NULL, 0);
    }
    return passing;
}

static void do_open(struct job *job) {
    struct page *p = calloc(1, sizeof *p);
    if (p == NULL) return;
    void *who = (void *)(uintptr_t)job->page;
    p->number = job->page;
    p->parent = (unsigned long)job->number;
    p->window = gtk_window_new(1 /* that no window manager manages */);
    p->site = (job->flag & (int32_t)PAGE_SITE) != 0;
    p->web = webkit_web_view_new_with_context(p->site ? site_context(job->flag & (int32_t)PAGE_KEEPS) : context);
    if (p->site) {
        g_signal_connect_data(p->web, "notify::title", (void (*)(void))title_changed, who, NULL, 0);
        g_signal_connect_data(p->web, "notify::uri", (void (*)(void))address_changed, who, NULL, 0);
        g_signal_connect_data(p->web, "notify::estimated-load-progress", (void (*)(void))state_changed, who, NULL, 0);
        g_signal_connect_data(p->web, "notify::is-loading", (void (*)(void))state_changed, who, NULL, 0);
        g_signal_connect_data(p->web, "load-failed", (void (*)(void))load_failed, who, NULL, 0);
        g_signal_connect_data(p->window, "key-press-event", (void (*)(void))key_left, who, NULL, 1 /* after the page */);
    } else {
        void *content = webkit_web_view_get_user_content_manager(p->web);
        webkit_user_content_manager_add_script(content, webkit_user_script_new(job->text, 1 /* the top frame */,
                                                                               0 /* at its start */, NULL, NULL));
        g_signal_connect_data(content, "script-message-received::ceeui", (void (*)(void))message_came, who, NULL, 0);
        webkit_user_content_manager_register_script_message_handler(content, "ceeui");
    }
    g_signal_connect_data(p->web, "decide-policy", (void (*)(void))page_decides, who, NULL, 0);
    g_signal_connect_data(p->web, "web-process-terminated", (void (*)(void))page_ended, who, NULL, 0);
    g_signal_connect_data(p->web, "button-press-event", (void (*)(void))pressed, who, NULL, 0);
    g_signal_connect_data(p->web, "focus-out-event", (void (*)(void))keys_went, who, NULL, 0);
    gtk_container_add(p->window, p->web);
    gtk_widget_realize(p->window);
    void *surface = gtk_widget_get_window(p->window);
    p->display = gdk_x11_display_get_xdisplay(gdk_window_get_display(surface));
    XReparentWindow(p->display, gdk_x11_window_get_xid(surface), p->parent, 0, 0);
    gtk_widget_show(p->web);
    p->next = pages;
    pages = p;
}

struct box { short x, y; unsigned short width, height; };

#define MOST_BOXES 64

/* Takes a hole out of the boxes, each of which becomes up to four; what there is no room for is left out. */
static int less(struct box *boxes, int count, int left, int top, int right, int bottom) {
    struct box made[MOST_BOXES];
    int n = 0;
    for (int i = 0; i < count; i++) {
        int l = boxes[i].x, t = boxes[i].y, r = l + boxes[i].width, b = t + boxes[i].height;
        int il = left > l ? left : l, it = top > t ? top : t, ir = right < r ? right : r, ib = bottom < b ? bottom : b;
        if (il >= ir || it >= ib) {
            if (n < MOST_BOXES) made[n++] = boxes[i];
            continue;
        }
        int parts[4][4] = {{l, t, r, it}, {l, ib, r, b}, {l, it, il, ib}, {ir, it, r, ib}};
        for (int k = 0; k < 4; k++) {
            int *part = parts[k];
            if (part[0] >= part[2] || part[1] >= part[3] || n == MOST_BOXES) continue;
            made[n++] = (struct box){(short)part[0], (short)part[1], (unsigned short)(part[2] - part[0]),
                                     (unsigned short)(part[3] - part[1])};
        }
    }
    memcpy(boxes, made, (size_t)n * sizeof *boxes);
    return n;
}

/* The numbers of a place are the job's bytes: the scale, the page's box, and those of the holes. */
static void do_place(struct page *p, struct job *job) {
    if (job->flag) {
        if (p->shown && p->length == job->length && memcmp(p->place, job->bytes, job->length) == 0) return;
        double at[5];
        memcpy(at, job->bytes, sizeof at);
        double scale = at[0];
        int left = (int)(at[1] * scale), top = (int)(at[2] * scale);
        int width = (int)(at[3] * scale), height = (int)(at[4] * scale);
        width = width < 1 ? 1 : width;
        height = height < 1 ? 1 : height;
        gtk_window_resize(p->window, width, height);
        gdk_window_move_resize(gtk_widget_get_window(p->window), left, top, width, height);
        struct box boxes[MOST_BOXES] = {{0, 0, (unsigned short)width, (unsigned short)height}};
        int count = 1;
        for (size_t from = sizeof at; from + 4 * sizeof(double) <= job->length; from += 4 * sizeof(double)) {
            double hole[4];
            memcpy(hole, job->bytes + from, sizeof hole);
            count = less(boxes, count, (int)(hole[0] * scale) - left, (int)(hole[1] * scale) - top,
                         (int)((hole[0] + hole[2]) * scale) - left, (int)((hole[1] + hole[3]) * scale) - top);
        }
        /* At once: what was covered and bared again between would flicker. */
        XShapeCombineRectangles(p->display, gdk_x11_window_get_xid(gtk_widget_get_window(p->window)),
                                0 /* what shows */, 0, 0, boxes, count, 0 /* is that alone */, 0);
        if (!p->shown) {
            gtk_widget_show(p->window);
            want_keys(p, 0);
        }
        /* What a hole had taken is empty. */
        gtk_widget_queue_draw(p->web);
        /* The job's bytes are the page's now. */
        free(p->place);
        p->place = job->bytes;
        p->length = job->length;
        job->bytes = NULL;
    } else if (p->shown) {
        leave_keys(p);
        gtk_widget_hide(p->window);
    }
    p->shown = job->flag != 0;
    XFlush(p->display);
}

static void do_give(struct job *job) {
    struct wanted **at = &wants;
    while (*at != NULL && (*at)->number != job->number) at = &(*at)->next;
    struct wanted *one = *at;
    if (one == NULL) return;
    *at = one->next;
    void *stream = g_memory_input_stream_new_from_data(g_memdup2(job->bytes, job->length), (ptrdiff_t)job->length, g_free);
    void *answer = webkit_uri_scheme_response_new(stream, (ptrdiff_t)job->length);
    webkit_uri_scheme_response_set_status(answer, (unsigned int)job->flag, NULL);
    webkit_uri_scheme_response_set_content_type(answer, job->text);
    void *headers = soup_message_headers_new(1 /* of an answer */);
    for (char *line = job->more; *line != 0;) {
        size_t whole = strcspn(line, "\n");
        int more = line[whole] == '\n';
        line[whole] = 0;
        char *colon = strchr(line, ':');
        if (colon != NULL && colon[1] == ' ') {
            *colon = 0;
            soup_message_headers_append(headers, line, colon + 2);
        }
        line += whole + (size_t)more;
    }
    /* It takes the headers over. */
    webkit_uri_scheme_response_set_http_headers(answer, headers);
    webkit_uri_scheme_request_finish_with_response(one->request, answer);
    g_object_unref(answer);
    g_object_unref(stream);
    g_object_unref(one->request);
    free(one);
}

static void do_close(uint32_t number) {
    struct page **at = &pages;
    while (*at != NULL && (*at)->number != number) at = &(*at)->next;
    struct page *p = *at;
    if (p == NULL) return;
    *at = p->next;
    if (p->shown) XSetInputFocus(p->display, p->parent, 2, 0);
    gtk_widget_destroy(p->window);
    XFlush(p->display);
    free(p->place);
    free(p);
}

static int do_job(void *data) {
    struct job *job = data;
    struct page *p = page_of(job->page);
    /* The editor's window may be gone already. */
    gdk_error_trap_push();
    switch (job->deed) {
    case KEEP: do_keep(job); break;
    case OPEN: do_open(job); break;
    case PLACE: if (p != NULL) do_place(p, job); break;
    case ZOOM: if (p != NULL) webkit_web_view_set_zoom_level(p->web, job->flag / 1000.0); break;
    case GO: if (p != NULL) webkit_web_view_load_uri(p->web, job->text); break;
    case DO:
        if (p == NULL) break;
        if (job->flag == PAGE_BACK) webkit_web_view_go_back(p->web);
        if (job->flag == PAGE_FORWARD) webkit_web_view_go_forward(p->web);
        if (job->flag == PAGE_RELOAD) webkit_web_view_reload(p->web);
        if (job->flag == PAGE_STOP) webkit_web_view_stop_loading(p->web);
        break;
    case RUN:
        if (p != NULL) webkit_web_view_evaluate_javascript(p->web, job->text, -1, NULL, NULL, NULL, NULL, NULL);
        break;
    case GIVE: do_give(job); break;
    case FOCUS:
        if (p == NULL || !p->shown) break;
        if (job->flag) {
            take_keys(p);
            gtk_widget_grab_focus(p->web);
        } else {
            leave_keys(p);
        }
        break;
    case CLOSE: do_close(job->page); break;
    }
    (void)gdk_error_trap_pop();
    free(job->text);
    free(job->more);
    free(job->bytes);
    free(job);
    return 0;
}

/* Drops the job when there is no memory for it. */
static void leave(struct job job, const char *text, const char *more, const uint8_t *bytes) {
    struct job *kept = malloc(sizeof *kept);
    if (kept == NULL) return;
    *kept = job;
    kept->text = strdup(text != NULL ? text : "");
    kept->more = strdup(more != NULL ? more : "");
    kept->bytes = malloc(job.length + 1);
    if (kept->text == NULL || kept->more == NULL || kept->bytes == NULL) {
        free(kept->text);
        free(kept->more);
        free(kept->bytes);
        free(kept);
        return;
    }
    if (job.length > 0) memcpy(kept->bytes, bytes, job.length);
    g_idle_add(do_job, kept);
}

static pthread_mutex_t start_lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t start_known = PTHREAD_COND_INITIALIZER;
static int started; /* 1 when it runs, -1 when it cannot */

static int load(void) {
    void *gtk = dlopen("libgtk-3.so.0", RTLD_LAZY | RTLD_GLOBAL);
    void *kit = gtk != NULL ? dlopen("libwebkit2gtk-4.1.so.0", RTLD_LAZY | RTLD_GLOBAL) : NULL;
    void *x11 = kit != NULL ? dlopen("libX11.so.6", RTLD_LAZY) : NULL;
    void *more = x11 != NULL ? dlopen("libXext.so.6", RTLD_LAZY) : NULL;
    if (more == NULL) return 0;
    /* dlsym looks in what a library itself was linked with too. */
    return PULL(gtk, gtk_init_check) && PULL(gtk, gtk_main) && PULL(gtk, gtk_window_new) &&
           PULL(gtk, gtk_container_add) && PULL(gtk, gtk_widget_show) && PULL(gtk, gtk_widget_hide) &&
           PULL(gtk, gtk_widget_realize) && PULL(gtk, gtk_widget_destroy) && PULL(gtk, gtk_widget_grab_focus) &&
           PULL(gtk, gtk_widget_queue_draw) &&
           PULL(gtk, gtk_widget_get_window) && PULL(gtk, gtk_window_resize) && PULL(gtk, gdk_set_allowed_backends) &&
           PULL(gtk, gdk_window_get_display) && PULL(gtk, gdk_x11_display_get_xdisplay) &&
           PULL(gtk, gdk_x11_window_get_xid) && PULL(gtk, gdk_window_move_resize) && PULL(gtk, gdk_window_get_events) && PULL(gtk, gdk_window_set_events) &&
           PULL(gtk, gdk_error_trap_push) &&
           PULL(gtk, gdk_error_trap_pop) && PULL(gtk, g_idle_add) && PULL(gtk, g_signal_connect_data) &&
           PULL(gtk, g_object_ref) && PULL(gtk, g_object_unref) && PULL(gtk, g_free) && PULL(gtk, g_memdup2) &&
           PULL(gtk, g_memory_input_stream_new_from_data) && PULL(x11, XReparentWindow) && PULL(x11, XSetInputFocus) &&
           PULL(x11, XGetInputFocus) &&
           PULL(x11, XFlush) && PULL(more, XShapeCombineRectangles) && PULL(kit, webkit_web_context_new_ephemeral) &&
           PULL(kit, webkit_web_context_register_uri_scheme) && PULL(kit, webkit_web_context_get_security_manager) &&
           PULL(kit, webkit_security_manager_register_uri_scheme_as_secure) &&
           PULL(kit, webkit_web_view_new_with_context) && PULL(kit, webkit_web_view_get_user_content_manager) &&
           PULL(kit, webkit_user_content_manager_register_script_message_handler) && PULL(kit, webkit_user_script_new) &&
           PULL(kit, webkit_user_content_manager_add_script) && PULL(kit, webkit_web_view_load_uri) &&
           PULL(kit, webkit_web_view_evaluate_javascript) && PULL(kit, webkit_javascript_result_get_js_value) &&
           PULL(kit, jsc_value_to_string) && PULL(kit, webkit_uri_scheme_request_get_uri) &&
           PULL(kit, webkit_uri_scheme_request_get_web_view) && PULL(kit, webkit_uri_scheme_response_new) &&
           PULL(kit, webkit_uri_scheme_response_set_status) && PULL(kit, webkit_uri_scheme_response_set_content_type) &&
           PULL(kit, webkit_uri_scheme_response_set_http_headers) &&
           PULL(kit, webkit_uri_scheme_request_finish_with_response) && PULL(kit, soup_message_headers_new) &&
           PULL(kit, soup_message_headers_append) && PULL(kit, webkit_navigation_policy_decision_get_navigation_action) &&
           PULL(kit, webkit_navigation_action_get_request) && PULL(kit, webkit_navigation_action_is_user_gesture) &&
           PULL(kit, webkit_uri_request_get_uri) && PULL(kit, webkit_policy_decision_use) &&
           PULL(kit, webkit_policy_decision_ignore) &&
           PULL(kit, webkit_response_policy_decision_get_response) &&
           PULL(kit, webkit_response_policy_decision_is_mime_type_supported) &&
           PULL(kit, webkit_uri_response_get_http_headers) &&
           PULL(kit, webkit_uri_response_get_uri) &&
           PULL(kit, soup_message_headers_get_one) &&
           PULL(kit, webkit_website_data_manager_new) &&
           PULL(kit, webkit_web_context_new_with_website_data_manager) &&
           PULL(kit, webkit_web_context_get_cookie_manager) &&
           PULL(kit, webkit_cookie_manager_set_persistent_storage) &&
           PULL(kit, webkit_web_view_go_back) &&
           PULL(kit, webkit_web_view_go_forward) &&
           PULL(kit, webkit_web_view_reload) &&
           PULL(kit, webkit_web_view_stop_loading) &&
           PULL(kit, webkit_web_view_set_zoom_level) &&
           PULL(kit, webkit_web_view_can_go_back) &&
           PULL(kit, webkit_web_view_can_go_forward) &&
           PULL(kit, webkit_web_view_is_loading) &&
           PULL(kit, webkit_web_view_get_estimated_load_progress) &&
           PULL(kit, webkit_web_view_get_title) &&
           PULL(kit, webkit_web_view_get_uri) &&
           PULL(kit, webkit_download_get_web_view) &&
           PULL(kit, webkit_download_get_request) &&
           PULL(kit, webkit_download_cancel) &&
           PULL(kit, webkit_network_error_quark) &&
           PULL(kit, webkit_policy_error_quark) &&
           PULL(gtk, gdk_event_get_keyval) &&
           PULL(gtk, gdk_event_get_state) &&
           PULL(gtk, gdk_keyval_to_lower) &&
           PULL(gtk, gdk_keyval_to_unicode) &&
           PULL(gtk, g_unichar_to_utf8);
}

/* When the program ends, the libraries are taken down while GTK's thread is still at work, on the pages just closed for
   one, and it would crash in them. So exit waits until that thread did what it was left, and then holds it. */
static pthread_mutex_t end_lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t end_known = PTHREAD_COND_INITIALIZER;
static pthread_t gtk_runs;
static int held;

static int hold(void *unused) {
    (void)unused;
    pthread_mutex_lock(&end_lock);
    held = 1;
    pthread_cond_signal(&end_known);
    pthread_mutex_unlock(&end_lock);
    for (;;) (void)pause();
    return 0;
}

static void hold_gtk(void) {
    if (pthread_equal(pthread_self(), gtk_runs)) return;
    struct timespec until;
    clock_gettime(CLOCK_REALTIME, &until);
    until.tv_sec += 2; /* a page that hangs is not to keep the program from ending */
    g_idle_add(hold, NULL);
    pthread_mutex_lock(&end_lock);
    while (!held && pthread_cond_timedwait(&end_known, &end_lock, &until) == 0) {}
    pthread_mutex_unlock(&end_lock);
}

static void *gtk_thread(void *unused) {
    (void)unused;
    int able = load();
    if (able) {
        gdk_set_allowed_backends("x11");
        able = gtk_init_check(NULL, NULL);
    }
    if (able) {
        context = webkit_web_context_new_ephemeral();
        webkit_web_context_register_uri_scheme(context, PAGE_SCHEME, request_came, NULL, NULL);
        webkit_security_manager_register_uri_scheme_as_secure(webkit_web_context_get_security_manager(context),
                                                              PAGE_SCHEME);
        g_signal_connect_data(context, "download-started", (void (*)(void))download_starts, NULL, NULL, 0);
    }
    pthread_mutex_lock(&start_lock);
    started = able ? 1 : -1;
    pthread_cond_signal(&start_known);
    pthread_mutex_unlock(&start_lock);
    if (able) gtk_main();
    return NULL;
}

int32_t ceeui_page_start(void) {
    if (started == 0) {
        pthread_t thread;
        if (pthread_create(&thread, NULL, gtk_thread, NULL) != 0) return 0;
        (void)pthread_detach(thread);
        pthread_mutex_lock(&start_lock);
        while (started == 0) pthread_cond_wait(&start_known, &start_lock);
        pthread_mutex_unlock(&start_lock);
        gtk_runs = thread;
        /* Only now: what is given to atexit last runs first, so before what the libraries gave it as they came. */
        if (started > 0) (void)atexit(hold_gtk);
    }
    return started > 0 ? ++news_waiters : 0;
}

void ceeui_page_keep(const char *folder) { leave((struct job){.deed = KEEP}, folder, NULL, NULL); }
void ceeui_page_plain(void) {}
uint32_t ceeui_page_open(uint64_t window, uint64_t view, const char *script, uint32_t flags) {
    (void)window; /* the app's own connection: GTK has another */
    leave((struct job){.deed = OPEN, .page = ++last_page, .number = view, .flag = (int32_t)flags}, script, NULL, NULL);
    return last_page;
}
void ceeui_page_place(uint32_t page, const double *box, double scale, int32_t shown, const double *holes, size_t count) {
    struct job job = {.deed = PLACE, .page = page, .flag = shown};
    double *numbers = shown ? malloc((5 + 4 * count) * sizeof *numbers) : NULL;
    if (shown && numbers == NULL) return;
    if (shown) {
        numbers[0] = scale;
        memcpy(numbers + 1, box, 4 * sizeof *numbers);
        if (count > 0) memcpy(numbers + 5, holes, 4 * count * sizeof *numbers);
        job.length = (5 + 4 * count) * sizeof *numbers;
    }
    leave(job, NULL, NULL, (const uint8_t *)numbers);
    free(numbers);
}
void ceeui_page_zoom(uint32_t page, double zoom) {
    leave((struct job){.deed = ZOOM, .page = page, .flag = (int32_t)(zoom * 1000 + 0.5)}, NULL, NULL, NULL);
}
void ceeui_page_go(uint32_t page, const char *address) { leave((struct job){.deed = GO, .page = page}, address, NULL, NULL); }
void ceeui_page_do(uint32_t page, int32_t what) { leave((struct job){.deed = DO, .page = page, .flag = what}, NULL, NULL, NULL); }
void ceeui_page_run(uint32_t page, const char *script) { leave((struct job){.deed = RUN, .page = page}, script, NULL, NULL); }
void ceeui_page_give(uint64_t request, int32_t status, const char *type, const char *headers, const uint8_t *bytes,
               size_t length) {
    leave((struct job){.deed = GIVE, .number = request, .flag = status, .length = length}, type, headers, bytes);
}
void ceeui_page_focus(uint32_t page, int32_t on) { leave((struct job){.deed = FOCUS, .page = page, .flag = on}, NULL, NULL, NULL); }
void ceeui_page_undoes(uint32_t page) { (void)page; }
uint32_t ceeui_page_stands(uint32_t page) {
    (void)page;
    return 0;
}
int32_t ceeui_page_undo(uint32_t page, int32_t again) {
    (void)page;
    (void)again;
    return 0;
}
void ceeui_page_close(uint32_t page) { leave((struct job){.deed = CLOSE, .page = page}, NULL, NULL, NULL); }

#else
int32_t ceeui_page_start(void) { return 0; }
uint64_t ceeui_page_wait(int32_t waiter, uint64_t known) {
    (void)waiter;
    (void)known;
    return 0;
}
void ceeui_page_wake(int32_t waiter) { (void)waiter; }
uint32_t ceeui_page_open(uint64_t window, uint64_t view, const char *script, uint32_t flags) {
    (void)window;
    (void)view;
    (void)script;
    (void)flags;
    return 0;
}
void ceeui_page_place(uint32_t page, const double *box, double scale, int32_t shown, const double *holes, size_t count) {
    (void)page;
    (void)box;
    (void)scale;
    (void)shown;
    (void)holes;
    (void)count;
}
void ceeui_page_zoom(uint32_t page, double zoom) {
    (void)page;
    (void)zoom;
}
void ceeui_page_go(uint32_t page, const char *address) {
    (void)page;
    (void)address;
}
void ceeui_page_keep(const char *folder) { (void)folder; }
void ceeui_page_plain(void) {}
void ceeui_page_do(uint32_t page, int32_t what) {
    (void)page;
    (void)what;
}
void ceeui_page_run(uint32_t page, const char *script) {
    (void)page;
    (void)script;
}
void ceeui_page_give(uint64_t request, int32_t status, const char *type, const char *headers, const uint8_t *bytes,
               size_t length) {
    (void)request;
    (void)status;
    (void)type;
    (void)headers;
    (void)bytes;
    (void)length;
}
void ceeui_page_focus(uint32_t page, int32_t on) {
    (void)page;
    (void)on;
}
void ceeui_page_undoes(uint32_t page) { (void)page; }
uint32_t ceeui_page_stands(uint32_t page) {
    (void)page;
    return 0;
}
int32_t ceeui_page_undo(uint32_t page, int32_t again) {
    (void)page;
    (void)again;
    return 0;
}
void ceeui_page_close(uint32_t page) { (void)page; }
int32_t ceeui_page_next(uint32_t *page, uint64_t *request, size_t *length) {
    (void)page;
    (void)request;
    (void)length;
    return PAGE_NOTHING;
}
void ceeui_page_take(uint8_t *into, size_t room) {
    (void)into;
    (void)room;
}
#endif
