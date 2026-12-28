// Node.js >= 18, no dependencies. Usage in the repo: node audit.mjs > paired.csv
// Optional argument: directory containing the two aggregate CSVs from REV.
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { join } from "node:path";

const rev = "33fb2e41a08d835debee2ba809c1c6bb9b103db6";
function input(name) {
  if (process.argv[2]) return readFileSync(join(process.argv[2], name), "utf8");
  const path = "docs/research/experiments/10-divides/" + name;
  return execFileSync("git", ["show", rev + ":" + path], { encoding: "utf8" });
}

function check(cond, message) {
  if (!cond) throw Error(message);
}

function paired(csv, short, long) {
  // The two pinned inputs have a plain, unquoted, comma-separated schema.
  const [header, ...lines] = csv.trim().split(/\r?\n/);
  const cols = header.split(",");
  const rows = new Map();
  for (const line of lines) {
    const fields = line.split(",");
    check(fields.length === cols.length && !line.includes('"'), "Unexpected CSV schema");
    const row = Object.fromEntries(cols.map((key, i) => [key, fields[i]]));
    if (row.kind && row.kind !== "change") continue;
    const lag = row.years ? +row.years : parseInt(row.to, 10) - parseInt(row.from, 10);
    if (lag !== short && lag !== long) continue;
    const id = row.from + ":" + (row.topic || "all");
    if (!rows.has(id)) rows.set(id, {});
    check(!rows.get(id)[lag], "Duplicate horizon");
    for (const name of ["kept", "factor", "factor_low", "factor_high"]) {
      check(row[name] && Number.isFinite(+row[name]), "Missing " + name);
      row[name] = +row[name];
    }
    rows.get(id)[lag] = row;
  }
  const pairs = [];
  for (const group of rows.values()) {
    const x = group[short], y = group[long];
    if (!x || !y) continue;
    check(x.people === y.people && x.strength_from === y.strength_from, "Different origin");
    pairs.push({ x, y, drop: 100 * (x.kept - y.kept) });
  }
  return pairs;
}

function include({x, y}, rule) {
  const a = x.factor, b = y.factor;
  if (rule === "all") return true;
  if (rule === "mutual") return Math.max(1, a, b) <= 1.25 * Math.min(1, a, b);
  if (rule === "ci90") return [x,y].every(r => r.factor_low > .80 && r.factor_high < 1.25);
  if (rule === "closer") return Math.abs(Math.log(b)) < Math.abs(Math.log(a));
  return Math.min(a, b) >= +rule && Math.max(a, b) <= 1 / +rule;
}

const mean = list => list.reduce((s, v) => s + v, 0) / list.length;
const unique = list => [...new Set(list)];

function summarize(pairs, system) {
  if (!pairs.length) return [0, 0, 0, "", "", "", "", "", ""];
  const block = p => Math.floor(parseInt(p.x.from, 10) / (system === "senate" ? 10 : 1));
  const blocks = unique(pairs.map(block));
  const loo = blocks.length < 2 ? [] : blocks.map(b =>
    mean(pairs.filter(p => block(p) !== b).map(p => p.drop)));
  return [
    pairs.length, unique(pairs.map(p => p.x.from)).length,
    unique(pairs.map(p => p.x.topic || "all")).length,
    mean(pairs.map(p => p.x.kept)).toFixed(6),
    mean(pairs.map(p => p.y.kept)).toFixed(6),
    mean(pairs.map(p => p.drop)).toFixed(3),
    pairs.filter(p => p.drop > 0).length,
    loo.length ? Math.min(...loo).toFixed(3) : "",
    loo.length ? Math.max(...loo).toFixed(3) : "",
  ];
}

// Compute the four cubic moments and the normalized fourth-order contrast
// on the 2D span of two orthonormal directions in the population example.
function moments(a, b) {
  const mul = (x,y) => x.map(row => [0,1].map(j => row[0]*y[0][j] + row[1]*y[1][j]));
  const tr = (...xs) => {
    const m = xs.reduce(mul);
    return m[0][0] + m[1][1];
  };
  const cubic = [tr(a,a,a), tr(b,b,b), tr(a,a,b), tr(b,b,a)];
  const [s, t] = cubic.map(Math.cbrt);
  const K = (cubic[2]/(s*s*t) + cubic[3]/(t*t*s)) / 2;
  const D = (tr(a,a,b,b) - tr(a,b,a,b)) / (s*t)**2;
  return [...cubic, K, D];
}

function verify() {
  const w = Math.cbrt(9/8);
  const mix = moments([[1,0],[0,.5]], [[.5,0],[0,1]]);
  const r = w*Math.sqrt(2)/3;
  const turn = moments([[w,0],[0,0]], [[2*w/3,r],[r,w/3]]);
  for (const [measured, target] of [[mix,0],[turn,2/9]]) {
    const expected = [9/8, 9/8, 3/4, 3/4, 2/3, target];
    check(measured.every((x,i) => Math.abs(x - expected[i]) < 1e-12), "Moment identity");
  }
  check(moments([[1,0],[0,0]], [[0,0],[0,1]])[5] === 0, "Orthogonal exception");
}

function audit(read) {
  verify();
  const out = ["system,short,long,rule,n,origins,strata,K_short,K_long,drop_pp,falling,min_leave_pp,max_leave_pp"];
  for (const [system, file, horizons] of [
    ["senate", "distances-senate.csv", [[2,8],[2,4]]],
    ["forum", "map-derstandard.csv", [[1,4],[2,4],[1,3]]],
  ]) {
    const csv = read(file);
    for (const [h,k] of horizons) {
      const pairs = paired(csv, h, k);
      for (const rule of ["all","0.75","0.80","0.85","mutual","ci90","closer"]) {
        const subset = pairs.filter(p => include(p, rule));
        out.push([system,h,k,rule,...summarize(subset, system)].join(","));
      }
    }
  }
  return out.join("\n");
}

console.log(audit(input));
