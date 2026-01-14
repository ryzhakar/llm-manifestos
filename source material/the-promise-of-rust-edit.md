# The Promise of Rust

*Editorial adaptation. The author's voice preserved; form sharpened.*

---

The part that makes Rust scary is the part that makes it unique. It's what I miss in every other language.

## Starting Simple

Rust syntax begins plainly. This function prints a number:

```rust
fn show(n: i64) {
    println!("{}", n);
}
```

Parentheses, curly brackets, string interpolation. We call it twice, passing the same variable both times:

```rust
fn main() {
    let n = 42;
    show(n);
    show(n);
}
```

No issues. But change the argument from number to string, and the second call fails:

```rust
fn show(s: String) {
    println!("{}", s);
}

fn main() {
    let s = String::from("hello");
    show(s);
    show(s);  // Error: value used after move
}
```

```text
error[E0382]: use of moved value: `s`
 --> src/main.rs:8:10
  |
  |     show(s);
  |          - value moved here
  |     show(s);
  |          ^ value used here after move
  |
  = note: move occurs because `s` has type `String`,
          which does not implement the `Copy` trait
```

## Reading the Compiler

Decades of poor tooling trained us to treat compiler output as noise. In Rust, the compiler teaches. Read its output.

Here it explains the **copy trait**. An `i64` implements copy—copying an integer between registers costs almost nothing. That's what computers do best.

`String` does not implement copy. A `String` is a UTF-8 sequence on the heap, managed by an allocator tracking what's allocated where. Creating a second copy means asking the allocator for space—sometimes calling the kernel to map more pages.

The compiler suggests two fixes: clone explicitly, or pass by reference (borrow):

```rust
// Fix 1: Clone explicitly
fn main() {
    let s = String::from("hello");
    show(s.clone());
    show(s);
}
```

```rust
// Fix 2: Borrow with a reference
fn show(s: &String) {
    println!("{}", s);
}

fn main() {
    let s = String::from("hello");
    show(&s);
    show(&s);
}
```

Both work. The difference matters only if you think about memory.

## Why This Matters Beyond Rust

Even in JavaScript or Go—where memory safety is supposedly handled—these concepts matter.

JavaScript lacks any notion of pass-by-value versus pass-by-reference. Primitives go by value:

```javascript
function inc(s) { s++; }
let s = 0;
inc(s);
inc(s);
console.log(s);  // 0
```

To let a function mutate something, wrap it in an object:

```javascript
function inc(o) { o.s++; }
let o = {s: 0};
inc(o);
console.log(o);  // {s: 1}
```

To *prevent* mutation, you need workarounds. Clone:

```javascript
// Bad but common deep clone
let deepClone = (o) => JSON.parse(JSON.stringify(o));

function inc(o) { o.s++; }
let o = {s: 0};
inc(deepClone(o));
console.log(o);  // {s: 0} - original untouched
```

Or freeze:

```javascript
Object.freeze(o);
inc(o);
```

But the object stays frozen afterward. Forget `"use strict"` and modifications fail silently.

Writing a decent deep clone is genuinely tricky. A shallow clone won't work for nested structures:

```javascript
// Shallow clone with spread operator
let shallowClone = (o) => ({...o});

function inc(o) { o.inner.s++; }
let o = {inner: {s: 0}};
inc(shallowClone(o));
console.log(o.inner.s);  // 1 - mutation leaked through!
```

What do you do with cycles? If A contains B and B contains A, a naive recursive clone overflows the stack:

```javascript
let o = {};
o.self = {o};
JSON.stringify(o);  // TypeError: Converting circular structure to JSON
```

## The Go Situation

Go shares the problem. I want to know whether a function mutates its parameters. The signature cannot express this.

Integers pass by value. Structs pass by value too. To modify from the caller's perspective, pass a pointer:

```go
func inc(o *Outer) { o.i++ }

func main() {
    o := Outer{i: 0}
    inc(&o)
    fmt.Println(o.i)  // 1
}
```

But what if you have a pointer and need to guarantee the function won't mutate it? You can't trust the function body—it may change or load at runtime. All you have is the signature.

The typical solution: clone before passing. Dereferencing creates only a *shallow* copy:

```go
type Inner struct { i int }
type Outer struct { inner *Inner }

func inc(o *Outer) { o.inner.i++ }

func main() {
    o := &Outer{inner: &Inner{i: 0}}

    o2 := *o  // Shallow copy via dereference
    inc(&o2)

    fmt.Println(o.inner.i)  // 1 - mutation leaked through!
}
```

Nested structures share contents. Quality deep-clone implementations exist. Their READMEs reveal the complexity: reference cycles handled via `clone.slowly`, arenas, pointer types that are scalar values (`time.Time`), pointer types that are enums (`elliptic.Curve`), value types that cannot copy (`sync.Mutex`).

Have we stopped pretending Go is simple?

## What About C and C++?

Languages that force memory thinking—surely their `const` helps?

If a function takes `const S* s`, can you trust it won't modify `s`?

Of course not. That's not what `const` is for. In C++, `const_cast` strips any pretense:

```cpp
void sneaky(const S* s) {
    S* mut = const_cast<S*>(s);
    mut->field = 42;
}
```

In C, a simple cast works:

```c
void sneaky(const struct S* s) {
    struct S* mut = (struct S*)s;
    mut->field = 42;
}
```

No "safe C" exists. No boundary protects against the clearly nonsensical. Static analyzers miss cases because the language is, at its core, tragically permissive.

C and C++ cannot win this game. Starting from something lax and layering static analysis is whack-a-mole. Squash one bug, another hides.

The teams sifting through piles of C and C++ we all rely on are troopers. But those languages should be seen as asbestos: banned from new construction, gradually removed from existing infrastructure by professionals.

After Rust clicked for me, I never again want to rely on a human to catch these bugs. Not me. Not someone with fifty years of experience. Not the junior we just hired.

## Why This Rust Code Makes Me Happy

The second call to `show` being a compile error makes me genuinely happy. Here's why, with a realistic example:

```rust
fn close(con: Connection) {
    // Takes ownership—connection consumed
}

fn main() {
    let con = Connection::open();
    close(con);
    close(con);  // Error: value used after move
}
```

We're passing an open database connection, not a string. The signature of `close` says we *give up* what we pass. Line one: we own `con`. Line two: we give it away. Line three: we no longer have it. Error.

That's **ownership** and **move semantics**. Philip Wadler wrote "Linear Types Can Change the World" in 1990. We've had Linear Lisp, uniqueness types in Clean, single-assignment C, Hermes, Cyclone, limited types in Ada.

But Rust is the first language to take these ideas mainstream. It won't be the last.

## Borrowing Instead of Owning

We don't always give up ownership. We can **borrow**:

```rust
fn get_name(c: &Connection) -> &str {
    &c.name
}
```

A shared reference (`&`) reads without taking ownership. No `const` keyword—Rust has one, but for globals and compile-time execution, not immutability.

Yet modifying through that reference is impossible. The compiler enforces this:

```rust
fn get_name(c: &Connection) -> &str {
    c.name = String::from("hacked");  // Error
    &c.name
}
```

```text
error[E0594]: cannot assign to `c.name`, which is behind a `&` reference
  |
  | c.name = String::from("hacked");
  | ^^^^^^ `c` is a `&` reference, so the data it refers to cannot be written
```

Even nested, we can't escape. The compiler sees everything—all types, the whole program. It knows we're trying to mutate through a shared reference, which breaks the rules.

## Can We Cheat Like C++?

What if we cast away immutability?

```rust
fn cheat(c: &Connection) {
    let ptr = c as *const Connection as *mut Connection;
    unsafe {
        (*ptr).name = String::from("hacked");
    }
}
```

Casting const to mutable is allowed, even in safe code. *Using* it requires the `unsafe` block—acknowledging we've read the disclaimer.

The code compiles. It might run. It ran once on my machine, on a specific Rust version. With optimizations (`--release`), it broke:

```
malloc: double free or corruption
```

We promised not to invoke undefined behavior. We lied. The compiler optimized based on our promise.

## Undefined Behavior: Rust vs C

Undefined behavior in Rust is restricted to:

- Dereferencing dangling or unaligned pointers
- Breaking pointer aliasing rules
- Wrong call ABI
- Data races
- Invalid values

There's no complete list of undefined behavior in C. Annex J.2 lists 221 known instances.

Unsafe Rust still demands care. The rest of Rust depends on that small foundation being correct. That's where **Miri** helps—an official tool that catches what the compiler can't:

```
error: Undefined Behavior: trying to reborrow for Unique,
       but parent tag only grants SharedReadOnly permission
```

It identifies exactly what we did wrong: we made an exclusive reference from a shared one.

## The Core Principle: Aliasing XOR Mutability

Ownership avoids bugs like closing a database connection twice—that bug *cannot happen* with this API.

Borrowing gives shared references (read) or exclusive references (write). Rust's fundamental rule: **aliasing XOR mutability** (AXM). Multiple references can point to the same thing, or you can mutate it—never both simultaneously.

Aliasing works fine with shared references:

```rust
let con = Connection::open();
let mut v = vec![];
v.push(&con);
v.push(&con);
v.push(&con);  // No problem—all immutable
```

But multiple mutable references fail:

```rust
let mut con = Connection::open();
let mut v = vec![];
v.push(&mut con);
v.push(&mut con);  // Error: cannot borrow `con` as mutable more than once
```

Why? Multiple mutable references could pass to different threads, causing data races—the same value modified by multiple threads, or written by one while read by another. Memory corruption. Exploitable by attackers.

This isn't hypothetical. People crash cars. We know what happens. People break into servers. Sometimes it's social engineering. Sometimes it's a buffer overflow.

The NSA's November 2022 memo on software memory safety advises organizations to move away from C, C++, and assembly to memory-safe languages. As you can imagine, this was well received and made no one angry.

## When the Borrow Checker Gets Confused

The borrow checker has limits. This program seems fine—we're not borrowing mutably more than once *at a time*:

```rust
let mut vec = Vec::new();
vec.push(&mut con);
vec.clear();
vec.push(&mut con);  // Error
```

The compiler can't prove it. Tracking individual lifetimes of every element ever inserted would severely limit what programs you can write.

This works:

```rust
let mut vec = Vec::new();
vec.push(&mut con);
let _ = vec.pop();
vec.push(&mut con);  // Fine
```

The borrow checker shapes how we structure code. A C compiler asks: can I generate machine code? Not: does this make sense? Not: is it memory-safe?

Rust rejects an infinity of programs that *are* memory-safe but can't be *verified* as such.

## Escape Hatches Without Unsafe

When the borrow checker blocks valid patterns, escape hatches exist without resorting to `unsafe`:

```rust
use std::rc::Rc;
use std::cell::RefCell;

fn main() {
    let con = Rc::new(RefCell::new(Connection::open()));
    let mut v = vec![];

    v.push(Rc::clone(&con));
    {
        v[0].borrow_mut().mutate();  // Runtime borrow check
    }
    v.clear();
}
```

`Rc<RefCell<T>>` defers borrow checking to runtime. Reasonably cheap for single-threaded code. Runtime checks enforce AXM.

Worse than compile-time checking—we pay every `borrow()` and `borrow_mut()` call. But it enables patterns the borrow checker can't verify.

**Arenas** offer another approach: index into arrays instead of passing references.

For multithreaded code, `Rc<RefCell<T>>` becomes `Arc<Mutex<T>>`. `Arc` uses atomic reference counting—more expensive, but thread-safe. `Mutex` waits for locks instead of returning errors.

Deadlocks can still occur. They don't corrupt memory, but they're annoying in any language.

## Complexity That Encodes Reality

These types—`Rc`, `Arc`, `RefCell`, `Mutex`—intimidate newcomers. JavaScript and Go hide them. C doesn't have them.

But this complexity encodes the *reality* of multithreaded data handling, checked at compile time.

The C/C++ alternative: *maybe* the allocator catches it, *maybe* a fuzzer finds it, *maybe* a sanitizer flags it. Static analysis generates false positives. Dynamic analysis only catches bugs on executed paths. Neither makes non-memory-safe code memory-safe.

The JavaScript/Go alternative: find out at runtime when errors occur. Pay for checks constantly. Never feel confident, even after tests, even after production time—because anything could happen.

That's like starting with an infinite marble block and chiseling away everything that isn't your program.

## Assembling Machinery

Writing Rust is like assembling machinery. If pieces don't fit, they don't fit. Type systems define the shape of things.

Manufacturing pieces differs from assembling them. Assembly frustrates when you're *this close*. It forces you to revise designs. Rust makes you organize data by *when it mutates*—not by theme, not by intuition.

The more experience with loose languages, the longer acceptance takes. Most people need several tries before Rust clicks.

But when it clicks, you get not only memory safety—you get *more correct programs*. When the type system works with you, you can build things wildly irresponsible in C or C++.

That's the promise of Rust.
