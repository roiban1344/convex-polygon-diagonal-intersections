// Exhaustive search: is there a set of multiple points of a convex decagon that satisfies all rules and has defect at least D?
//
// Written independently of the program that found the rules.  It reads only the rules, one per line; rotations,
// reflections, the application to subsets of the vertices, the placements of the points on 4 and 5 diagonals and
// compatibility are computed here.  No linear programming, and no rule is added during the search.
//
// A state is a partial choice of the points on exactly 3 diagonals; the set C of the points on 4 and 5 diagonals is fixed
// first.  The "if" part of a rule means "these diagonals meet in one point", so everything contained in a point of C holds.
//
//   rustc -O -C target-cpu=native -o search search.rs
//   search rules.txt 10 D run log threads [first last] [C ...]   all placements C, or a range, or one; resumes from log
//   search rules.txt 10 D list                                   the placements of the points on 4 and 5 diagonals
//   search rules.txt 10 m has points(comma separated) C ...      control: is this set (m points on 3 diagonals) admitted?
//   search rules.txt n m enum C ...                              counts the sets with at least m points on 3 diagonals
// WITH=1023 in the environment restricts "run" to the placements that contain the point 1023 (on 5 diagonals).
// Line of rules.txt: number of vertices, "then" (0 if none), "if" ...; sets of ends are written as bit masks.
use std::collections::{BTreeSet, HashMap, HashSet, VecDeque};
use std::io::{BufRead, Write};
use std::sync::atomic::{AtomicBool, AtomicU64, AtomicUsize, Ordering::*};
use std::sync::{Arc, Mutex};

type M = [u64; 4];
const Z: M = [0; 4];
#[inline(always)] fn has(a: &M, i: usize) -> bool { a[i >> 6] >> (i & 63) & 1 == 1 }
#[inline(always)] fn set(a: &mut M, i: usize) { a[i >> 6] |= 1 << (i & 63) }
#[inline(always)] fn clr(a: &mut M, i: usize) { a[i >> 6] &= !(1 << (i & 63)) }
#[inline(always)] fn and(a: &M, b: &M) -> M { [a[0] & b[0], a[1] & b[1], a[2] & b[2], a[3] & b[3]] }
#[inline(always)] fn sub(a: &M, b: &M) -> M { [a[0] & !b[0], a[1] & !b[1], a[2] & !b[2], a[3] & !b[3]] }
#[inline(always)] fn cnt(a: &M) -> u32 { a[0].count_ones() + a[1].count_ones() + a[2].count_ones() + a[3].count_ones() }
#[inline(always)] fn nil(a: &M) -> bool { a[0] | a[1] | a[2] | a[3] == 0 }
#[inline(always)] fn first(a: &M) -> usize { for k in 0..4 { if a[k] != 0 { return k * 64 + a[k].trailing_zeros() as usize } } 999 }
fn items(a: &M) -> Vec<usize> { (0..256).filter(|&i| has(a, i)).collect() }

/// diagonals of a set of ends
fn chords(p: u32) -> Vec<(u32, u32)> {
    let e: Vec<u32> = (0..32).filter(|i| p >> i & 1 == 1).collect();
    let k = e.len() / 2;
    (0..k).map(|i| (e[i], e[i + k])).collect()
}

struct World {
    n: usize,
    pole: Vec<u32>,
    id: HashMap<u32, usize>,
    ntri: usize,
    clash: Vec<M>,       // shares two or more diagonals
    within: Vec<M>,      // contained in the point, on fewer diagonals
    sym: Vec<Vec<usize>>,
    forb: Vec<M>,
    imp: Vec<(M, usize)>,
    avoid: Vec<M>,       // points on 3 diagonals without the end v
}

fn world(path: &str, n: usize) -> World {
    let mut pole: Vec<u32> = vec![];
    for k in [6u32, 8, 10] { for s in 0u32..1 << n { if s.count_ones() == k { pole.push(s) } } }
    let ntri = pole.iter().filter(|p| p.count_ones() == 6).count();
    let id: HashMap<u32, usize> = pole.iter().enumerate().map(|(i, &p)| (p, i)).collect();
    let ch: Vec<Vec<(u32, u32)>> = pole.iter().map(|&p| chords(p)).collect();
    let (mut clash, mut within) = (vec![Z; pole.len()], vec![Z; pole.len()]);
    for i in 0..pole.len() { for j in 0..pole.len() { if i != j {
        let c = ch[i].iter().filter(|d| ch[j].contains(d)).count();
        if c >= 2 { set(&mut clash[i], j) }
        if c == ch[j].len() { set(&mut within[i], j) }
    } } }
    let img = |p: u32, f: &dyn Fn(usize) -> usize| (0..n).filter(|i| p >> i & 1 == 1).fold(0u32, |a, i| a | 1 << f(i));
    let mut sym = vec![];
    for r in 0..n { for s in 0..2 {
        sym.push(pole.iter().map(|&p| id[&img(p, &|i| if s == 0 { (i + r) % n } else { (n + r - i) % n })]).collect());
    } }
    let (mut forb, mut imp) = (vec![], vec![]);
    for l in std::io::BufReader::new(std::fs::File::open(path).unwrap()).lines() {
        let v: Vec<u32> = l.unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
        let (m, then, ifs) = (v[0] as usize, v[1], &v[2..]);
        if m > n { continue }
        for w in 0u32..1 << n { if w.count_ones() as usize == m {
            let pos: Vec<usize> = (0..n).filter(|i| w >> i & 1 == 1).collect();
            for r in 0..m { for s in 0..2 {
                let f = |i: usize| pos[if s == 0 { (i + r) % m } else { (m + r - i) % m }];
                let mut x = Z;
                for &p in ifs { set(&mut x, id[&img(p, &f)]) }
                if then == 0 { forb.push(x) } else { imp.push((x, id[&img(then, &f)])) }
            } }
        } }
    }
    forb.sort_unstable(); forb.dedup(); imp.sort_unstable(); imp.dedup();
    let avoid = (0..n).map(|v| { let mut x = Z; for i in 0..ntri { if pole[i] >> v & 1 == 0 { set(&mut x, i) } } x }).collect();
    World { n, pole, id, ntri, clash, within, sym, forb, imp, avoid }
}

#[derive(Clone)]
struct Node {
    need: i32,
    cand: M,
    got: M,
    nb: Vec<M>, // compatible candidates
    room: [i32; 10],
    forb: Vec<M>,
    imp: Vec<(M, u16)>,
}
fn blank() -> Node { Node { need: 0, cand: Z, got: Z, nb: vec![Z; 256], room: [0; 10], forb: vec![], imp: vec![] } }

/// Theorem on nonagons: with 0, 1, 2, 3 points on 4 diagonals there are at most 16, 12, 11, 7 points on 3 diagonals
const CAP: [i32; 4] = [16, 12, 11, 7];
/// how many points on 3 diagonals may still remain in the nonagon without v
fn rooms(w: &World, c: &[usize]) -> Option<[i32; 10]> {
    let mut r = [i32::MAX / 100; 10];
    if w.n != 10 { return Some(r) }
    for v in 0..10 {
        let (mut four, mut three) = (0, 0);
        for &q in c {
            let on = w.pole[q] >> v & 1 == 1;
            if w.pole[q].count_ones() == 10 || !on { four += 1 } else { three += 1 }
        }
        if four > 3 { return None }
        r[v] = CAP[four] - three;
        if r[v] < 0 { return None }
    }
    Some(r)
}

/// put what remains of a clause into the child; false = contradiction
#[inline(always)]
fn put(ch: &mut Node, m: M, all: bool) -> bool {
    if !nil(&sub(&m, &ch.cand)) { return true } // contains a point that is excluded
    let k = cnt(&m) as i32;
    if k == 0 { return false }
    if k == 1 { ch.cand = sub(&ch.cand, &m); return true }
    if k == 2 { let a = first(&m); let mut t = m; clr(&mut t, a); let b = first(&t); clr(&mut ch.nb[a], b); clr(&mut ch.nb[b], a); return true }
    // stop after `need` more points: longer clauses cannot act (kept when counting)
    if all || k <= ch.need { ch.forb.push(m) }
    true
}

/// add the point i; false = contradiction
fn include(w: &World, p: &Node, i: usize, ch: &mut Node, all: bool) -> bool {
    ch.got = p.got; ch.need = p.need; ch.room = p.room; ch.cand = p.cand;
    let c0 = and(&p.cand, &p.nb[i]);
    for k in 0..4 { let mut x = c0[k]; while x != 0 { let j = k * 64 + x.trailing_zeros() as usize; x &= x - 1; ch.nb[j] = p.nb[j] } }
    ch.nb[i] = p.nb[i];
    let mut next = Some(i);
    let mut own = false; // from the second time on, shrink the own table
    let (mut f, mut g) = (std::mem::take(&mut ch.forb), std::mem::take(&mut ch.imp));
    f.clear(); g.clear();
    while let Some(i) = next.take() {
        set(&mut ch.got, i);
        ch.need -= 1;
        ch.cand = and(&ch.cand, &ch.nb[i]);
        clr(&mut ch.cand, i);
        for v in 0..w.n { if has(&w.avoid[v], i) {
            ch.room[v] -= 1;
            if ch.room[v] < 0 { ch.forb = f; ch.imp = g; return false }
        } }
        for v in 0..w.n { if ch.room[v] == 0 { ch.cand = sub(&ch.cand, &w.avoid[v]) } }
        let (of, og) = if own { (std::mem::take(&mut f), std::mem::take(&mut g)) } else { (vec![], vec![]) };
        ch.forb = if own { Vec::with_capacity(of.len()) } else { std::mem::take(&mut f) };
        ch.imp = if own { Vec::with_capacity(og.len()) } else { std::mem::take(&mut g) };
        let (sf, sg): (&[M], &[(M, u16)]) = if own { (&of, &og) } else { (&p.forb, &p.imp) };
        let mut e = Z; set(&mut e, i);
        let mut ok = true;
        for m in sf { if !put(ch, sub(m, &e), all) { ok = false; break } }
        if ok { for &(m, q) in sg {
            let (m, q) = (sub(&m, &e), q as usize);
            if has(&ch.got, q) || !nil(&sub(&m, &ch.cand)) { continue }
            if !has(&ch.cand, q) { if !put(ch, m, all) { ok = false; break } continue }
            if nil(&m) { next = Some(q); }
            if all || (cnt(&m) as i32) <= ch.need { ch.imp.push((m, q as u16)) }
        } }
        if !ok { return false }
        if let Some(q) = next { if !has(&ch.cand, q) { return false } f = std::mem::take(&mut ch.forb); g = std::mem::take(&mut ch.imp); own = true; }
    }
    true
}

/// branching points: all candidates outside need-1 classes of pairwise incompatible points; none if the bound fails
fn branches(w: &World, p: &Node, out: &mut Vec<usize>) {
    out.clear();
    let tot = cnt(&p.cand) as i32;
    if tot < p.need { return }
    if w.n == 10 {
        let mut s = 0;
        for v in 0..10 { s += p.room[v].min(cnt(&and(&p.cand, &w.avoid[v])) as i32) }
        if s < 4 * p.need { return } // each point on 3 diagonals remains in 4 of the 10 nonagons
    }
    let mut ord: [(u32, u16); 256] = [(0, 0); 256];
    let mut len = 0;
    for k in 0..4 { let mut x = p.cand[k]; while x != 0 {
        let j = k * 64 + x.trailing_zeros() as usize; x &= x - 1;
        ord[len] = (cnt(&and(&p.cand, &p.nb[j])), j as u16); len += 1;
    } }
    ord[..len].sort_unstable();
    // classes are built starting from the point with the fewest compatible points
    let mut left = p.cand;
    for _ in 0..(p.need - 1).max(0) {
        if nil(&left) { return }
        let mut q = left;
        while !nil(&q) {
            let (mut best, mut bd) = (0, u32::MAX);
            for k in 0..4 { let mut x = q[k]; while x != 0 {
                let j = k * 64 + x.trailing_zeros() as usize; x &= x - 1;
                let d = cnt(&and(&q, &p.nb[j]));
                if d < bd { bd = d; best = j }
            } }
            clr(&mut left, best); clr(&mut q, best);
            q = sub(&q, &p.nb[best]);
        }
    }
    for &(_, j) in &ord[..len] { if has(&left, j as usize) { out.push(j as usize) } }
}

struct Job { name: String, open: AtomicUsize, nodes: AtomicU64 }
struct Shared { q: Mutex<VecDeque<(Node, Arc<Job>)>>, idle: AtomicUsize, queued: AtomicUsize, end: AtomicBool, log: Mutex<std::fs::File>, found: AtomicUsize }
impl Shared {
    fn push(&self, n: Node, j: Arc<Job>) { j.open.fetch_add(1, SeqCst); let mut q = self.q.lock().unwrap(); q.push_back((n, j)); self.queued.store(q.len(), SeqCst); }
    fn pop(&self) -> Option<(Node, Arc<Job>)> { let mut q = self.q.lock().unwrap(); let r = q.pop_front(); self.queued.store(q.len(), SeqCst); r }
    fn close(&self, j: &Job) { if j.open.fetch_sub(1, SeqCst) == 1 {
        let mut f = self.log.lock().unwrap(); writeln!(f, "{} NONE {}", j.name, j.nodes.load(SeqCst)).unwrap(); f.flush().unwrap(); } }
}

fn dfs(w: &World, sh: &Shared, job: &Arc<Job>, stack: &mut [Node], nodes: &mut u64, depth: usize) {
    *nodes += 1;
    let (p, rest) = stack.split_first_mut().unwrap();
    if p.need <= 0 {
        let s: Vec<String> = items(&p.got).iter().map(|&i| w.pole[i].to_string()).collect();
        if sh.found.fetch_add(1, SeqCst) < 100000 { println!("FOUND {} : {}", job.name, s.join(" ")) }
        return;
    }
    let mut b = vec![];
    branches(w, p, &mut b);
    for i in b {
        if !has(&p.cand, i) { continue }
        if include(w, p, i, &mut rest[0], false) {
            if depth < 8 && sh.idle.load(Relaxed) > 0 && sh.queued.load(Relaxed) < 2 { sh.push(rest[0].clone(), job.clone()) }
            else { dfs(w, sh, job, rest, nodes, depth + 1) }
        }
        clr(&mut p.cand, i);
    }
}

fn enumerate(w: &World, stack: &mut [Node], out: &mut BTreeSet<Vec<usize>>, same: &[&Vec<usize>], raw: &mut u64) {
    let (p, rest) = stack.split_first_mut().unwrap();
    if p.need <= 0 {
        *raw += 1;
        let s = items(&p.got);
        out.insert(same.iter().map(|g| { let mut t: Vec<usize> = s.iter().map(|&i| g[i]).collect(); t.sort(); t }).min().unwrap());
    }
    let mut b = vec![];
    if p.need <= 0 { b = items(&p.cand) } else { branches(w, p, &mut b) }
    for i in b {
        if !has(&p.cand, i) { continue }
        if include(w, p, i, &mut rest[0], true) { enumerate(w, rest, out, same, raw) }
        clr(&mut p.cand, i);
    }
}

/// root of a placement C; None = contradiction
fn root(w: &World, c: &[usize], need: i32, all: bool) -> Option<Node> {
    let mut nd = blank();
    nd.need = need;
    nd.room = rooms(w, c)?;
    let (mut hold, mut inner) = (Z, Z);
    for &q in c { set(&mut hold, q); for j in 0..4 { hold[j] |= w.within[q][j]; inner[j] |= w.within[q][j] } }
    for i in 0..w.ntri { if !has(&inner, i) && c.iter().all(|&q| !has(&w.clash[q], i)) { set(&mut nd.cand, i) } }
    let full = nd.cand;
    for i in items(&full) { nd.nb[i] = sub(&full, &w.clash[i]); clr(&mut nd.nb[i], i) }
    let mut force = vec![];
    for m in &w.forb { if !put(&mut nd, sub(m, &hold), all) { return None } }
    for &(m, q) in &w.imp {
        let m = sub(&m, &hold);
        if has(&hold, q) || !nil(&sub(&m, &nd.cand)) { continue }
        if !has(&nd.cand, q) { if !put(&mut nd, m, all) { return None } continue }
        if nil(&m) { force.push(q) } else if all || cnt(&m) as i32 <= need { nd.imp.push((m, q as u16)) }
    }
    for v in 0..w.n { if nd.room[v] == 0 { nd.cand = sub(&nd.cand, &w.avoid[v]) } }
    for q in force {
        if has(&nd.got, q) { continue }
        if !has(&nd.cand, q) { return None }
        let mut ch = blank();
        if !include(w, &nd, q, &mut ch, all) { return None }
        nd = ch;
    }
    Some(nd)
}

/// placements of the points on 4 and 5 diagonals up to rotation and reflection that can reach defect d
fn placements(w: &World, d: i32) -> Vec<(i32, Vec<usize>)> {
    let big: Vec<usize> = (w.ntri..w.pole.len()).collect();
    let canon = |c: &[usize]| w.sym.iter().map(|g| { let mut t: Vec<usize> = c.iter().map(|&i| g[i]).collect(); t.sort(); t }).min().unwrap();
    let (mut seen, mut level): (BTreeSet<Vec<usize>>, Vec<Vec<usize>>) = (BTreeSet::new(), vec![vec![]]);
    seen.insert(vec![]);
    while !level.is_empty() {
        let mut nx = vec![];
        for c in &level { for &q in &big { if c.iter().all(|&x| x != q && !has(&w.clash[x], q)) {
            let mut t = c.clone(); t.push(q);
            // only the number of points on 4 diagonals in each nonagon is used to stop here
            if (0..w.n).any(|v| t.iter().filter(|&&x| w.pole[x].count_ones() == 10 || w.pole[x] >> v & 1 == 0).count() > 3) { continue }
            let t = canon(&t);
            if seen.insert(t.clone()) { nx.push(t) }
        } } }
        level = nx;
    }
    let mut out = vec![];
    for c in seen { if let Some(r) = rooms(w, &c) {
        let extra: i32 = c.iter().map(|&q| if w.pole[q].count_ones() == 8 { 5 } else { 9 }).sum();
        let need = ((d - extra + 1).div_euclid(2)).max(0);
        if r.iter().sum::<i32>() >= 4 * need { out.push((need, c)) }
    } }
    out
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let n: usize = a[2].parse().unwrap();
    let d: i32 = a[3].parse().unwrap();
    let w = world(&a[1], n);
    eprintln!("points {} forbidden sets {} implications {}", w.pole.len(), w.forb.len(), w.imp.len());
    let parse = |s: &[String]| -> Vec<usize> { let mut c: Vec<usize> = s.iter().map(|x| w.id[&x.parse::<u32>().unwrap()]).collect(); c.sort(); c };
    let name = |c: &[usize]| c.iter().map(|&q| w.pole[q].to_string()).collect::<Vec<_>>().join(",");
    match a[4].as_str() {
        "list" => for (k, c) in placements(&w, d) { println!("{} {}", k, name(&c)) },
        "enum" => {
            let c = parse(&a[5..]);
            let same: Vec<&Vec<usize>> = w.sym.iter().filter(|g| c.iter().all(|&q| c.contains(&g[q]))).collect();
            let (mut out, mut raw) = (BTreeSet::new(), 0);
            if let Some(r) = root(&w, &c, d, true) {
                let mut st = vec![r]; st.extend((0..60).map(|_| blank()));
                enumerate(&w, &mut st, &mut out, &same, &mut raw);
            }
            println!("sets {} orbits {}", raw, out.len());
        }
        // control: the candidates are restricted to the given points
        "has" => {
            let c = parse(&a[6..]);
            let mut only = Z;
            for x in a[5].split(',') { set(&mut only, w.id[&x.parse::<u32>().unwrap()]) }
            let (mut out, mut raw) = (BTreeSet::new(), 0);
            if let Some(mut r) = root(&w, &c, d, true) {
                r.cand = and(&r.cand, &only);
                let mut st = vec![r]; st.extend((0..60).map(|_| blank()));
                enumerate(&w, &mut st, &mut out, &[&w.sym[0]], &mut raw);
            }
            println!("{}", if raw == 1 { "admitted" } else { "not admitted" });
        }
        "run" => {
            let done: HashSet<String> = std::fs::read_to_string(&a[5]).unwrap_or_default().lines()
                .filter(|l| l.contains(" NONE ")).map(|l| l.split(" NONE").next().unwrap().to_string()).collect();
            let threads: usize = a[6].parse().unwrap();
            let mut cfg = placements(&w, d);
            if a.len() > 8 { let (lo, hi): (usize, usize) = (a[7].parse().unwrap(), a[8].parse().unwrap()); let h = hi.min(cfg.len()); cfg = cfg[lo.min(h)..h].to_vec() }
            if a.len() > 9 { let t = a[9..].to_vec(); let c = parse(&t);
                let extra: i32 = c.iter().map(|&q| if w.pole[q].count_ones() == 8 { 5 } else { 9 }).sum();
                cfg = vec![((d - extra + 1).div_euclid(2).max(0), c)] }
            // WITH: only placements that contain this point
            if let Ok(x) = std::env::var("WITH") { let q = w.id[&x.parse::<u32>().unwrap()]; cfg.retain(|(_, c)| c.contains(&q)) }
            // light placements first
            cfg.sort();
            let log = std::fs::OpenOptions::new().create(true).append(true).open(&a[5]).unwrap();
            let sh = Shared { q: Mutex::new(VecDeque::new()), idle: AtomicUsize::new(0), queued: AtomicUsize::new(0), end: AtomicBool::new(false), log: Mutex::new(log), found: AtomicUsize::new(0) };
            std::thread::scope(|s| {
                for _ in 0..threads { s.spawn(|| {
                    let mut st: Vec<Node> = (0..60).map(|_| blank()).collect();
                    let mut waiting = false;
                    loop {
                        match sh.pop() {
                            Some((nd, job)) => {
                                if waiting { sh.idle.fetch_sub(1, SeqCst); waiting = false }
                                st[0] = nd;
                                let mut k = 0;
                                dfs(&w, &sh, &job, &mut st, &mut k, 0);
                                job.nodes.fetch_add(k, SeqCst);
                                sh.close(&job);
                            }
                            None => {
                                if !waiting { sh.idle.fetch_add(1, SeqCst); waiting = true }
                                if sh.end.load(SeqCst) && sh.idle.load(SeqCst) == threads { break }
                                std::thread::sleep(std::time::Duration::from_micros(200));
                            }
                        }
                    }
                }); }
                let (mut dead, mut total) = (0, 0);
                for (need, c) in &cfg {
                    let nm = format!("[{}]", name(c));
                    if done.contains(&nm) { continue }
                    total += 1;
                    let head = Arc::new(Job { name: nm.clone(), open: AtomicUsize::new(1), nodes: AtomicU64::new(1) });
                    let r = root(&w, c, *need, false);
                    if r.is_none() { dead += 1 }
                    if let Some(mut p) = r {
                        if p.need <= 0 { println!("FOUND {} : root", nm); sh.found.fetch_add(1, SeqCst); }
                        let same: Vec<&Vec<usize>> = w.sym.iter().filter(|g| c.iter().all(|&q| c.contains(&g[q]))).collect();
                        let mut b = vec![];
                        loop {
                            // if a set contains one of the symmetric points, another contains the representative
                            branches(&w, &p, &mut b);
                            if b.is_empty() { break }
                            let i = b[0];
                            let bn = format!("{} {}", nm, w.pole[i]);
                            if !done.contains(&bn) {
                                let mut ch = blank();
                                if include(&w, &p, i, &mut ch, false) {
                                    while sh.queued.load(SeqCst) >= 2 { std::thread::sleep(std::time::Duration::from_micros(200)) }
                                    sh.push(ch, Arc::new(Job { name: bn, open: AtomicUsize::new(0), nodes: AtomicU64::new(0) }));
                                }
                            }
                            for g in &same { clr(&mut p.cand, g[i]) }
                        }
                    }
                    // the number of branches is compared with the number of NONE lines afterwards
                    head.nodes.store(b_count(&w, c, *need), SeqCst);
                    sh.log.lock().unwrap().write_all(format!("{} BRANCHES {}\n", nm, head.nodes.load(SeqCst)).as_bytes()).unwrap();
                }
                sh.end.store(true, SeqCst);
                eprintln!("placements {} contradiction at the root {}", total, dead);
            });
            println!("END found {}", sh.found.load(SeqCst));
        }
        _ => panic!(),
    }
}

/// number of branches at the root without contradiction
fn b_count(w: &World, c: &[usize], need: i32) -> u64 {
    let Some(mut p) = root(w, c, need, false) else { return 0 };
    let same: Vec<&Vec<usize>> = w.sym.iter().filter(|g| c.iter().all(|&q| c.contains(&g[q]))).collect();
    let (mut b, mut k) = (vec![], 0);
    loop {
        branches(w, &p, &mut b);
        if b.is_empty() { return k }
        let i = b[0];
        if include(w, &p, i, &mut blank(), false) { k += 1 }
        for g in &same { clr(&mut p.cand, g[i]) }
    }
}
