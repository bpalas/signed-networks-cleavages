use std::{env, process::Command};

fn output(cmd: &str, args: &[&str]) -> String {
    Command::new(cmd)
        .args(args)
        .output()
        .ok()
        .filter(|r| r.status.success())
        .map(|r| String::from_utf8_lossy(&r.stdout).trim().to_string())
        .unwrap_or_else(|| "unknown".into())
}
fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed=../.git/HEAD");
    let head = output("git", &["symbolic-ref", "-q", "HEAD"]);
    if head.starts_with("refs/") {
        println!("cargo:rerun-if-changed=../.git/{head}");
    }
    println!(
        "cargo:rustc-env=BUILD_COMMIT={}",
        output("git", &["rev-parse", "HEAD"])
    );
    println!(
        "cargo:rustc-env=COMPILER={}",
        output(&env::var("RUSTC").unwrap(), &["--version"])
    );
}
