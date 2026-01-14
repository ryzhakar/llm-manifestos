# The Promise of Rust

The part that makes Rust scary is the part that makes it unique. And it's also what I miss in other programming languages. Let me explain.

## Starting Simple

Rust syntax starts simple. This function prints a number. We've got all the things that we get from C family languages syntactically. We've got parentheses, we've got curly brackets, we got a string interpolation, which is not very C-like, I guess. And this is how we would call that show function from a main function. And we can even call it twice if we want. We can pass it the same variable n two times with no issues whatsoever.

However, if we were to change the type of the argument from a number to a string, then it wouldn't work anymore.

## Reading the Compiler

Decades of poor tooling have taught us collectively to treat the output of compilers as noise that we can safely ignore while searching for the actual problem. But in Rust, the compiler is designed to teach. You actually have to read the output. It even has pretty colors that I captured here.

Here, it's teaching us about the copy trait. i64 does implement copy because copying an integer from one register to another is very fast. Manipulating numbers like these is something that computers are very good at. That's why we make computers in the first place.

String, on the other hand, does not implement copy. The string type specifically with a capital S refers to a valid UTF-8 sequence stored somewhere on the heap. The heap is a memory area managed by an allocator, which has to keep track of what is allocated where. When we create a second copy of a string, we first have to ask the allocator to reserve enough space for the copy. Most of the time, the allocator gets to reuse something that was freed recently, but it can end up calling all the way to the kernel, for example, if it needs to map more memory pages.

And that's what the compiler suggests here in the help section. And indeed, the following program does work. The other suggestion was passing the string by reference, also called borrowing the string, and it works just as well in this case. Note that taking an ampersand capital S string is very unnatural in Rust, and we would do something different, but it's not relevant for this discussion right now. So I'm focusing my mind very hard to ignore it.

## Why This Matters Beyond Rust

The difference between these two suggestions only makes sense if you're used to thinking about memory management. In other words, if you come from non-garbage collected languages like C or C++. However, it is relevant even if you're coming from languages like JavaScript or Go, where memory safety is a lesser concern. Because C Go isn't Go, but it still exists, and so do native Node.js add-ons.

JavaScript simply doesn't have the concept of passing something by value or by reference. Primitive types like numbers are passed by value, which means this program passes two different copies of s to the inc function and ends up printing zero twice. If we wanted the inc function to be able to modify or mutate something that we're passing, it would need to put it in an object first and then pass that object, like so.

On the other hand, if we wanted to make sure that inc could not mutate something we pass it, even though we're passing it in an object, then we'd have limited options. We could pass inc a clone of our actual object, making sure that the original remains untouched. Now I personally would not ship that clone function in production, but a lot of people have.

Just taking a second to point out that if the code in the video is hard to follow, if it's going too fast, there is a text version of that video available on my blog. Patrons ten euros per month or above get to read it right now and it's gonna unlock for everyone six months later. I've been doing this a few times now. It's a nice model because eventually everyone gets access to the knowledge. There's that exclusivity window to show patrons that they're paying for my rent and I really appreciate that. So, thank you.

Another option is freezing the object with object.freeze, which would prevent modifying the object's properties and adding new ones and deleting object properties. However, the object remains frozen after the call to inc. And if you forget to enable strict mode in browsers by slapping use strict at the beginning of your code—yes, that's really how you turn on strict mode in browsers—any modifications are silently ignored instead of throwing exceptions. I'm still not entirely clear on why object.freeze exists, like what it's useful for. I feel like it's very rarely what you want, but you know, tell me in the comments if you're using it, I guess.

## The Go Situation

The situation isn't much better in the Go language, another popular option. I just want to be able to tell if a function is going to mess with its parameters, whether it'll be able to mutate them or not. And in Go, as in JavaScript, we're not really able to express that.

This program prints zero twice because integers, like in JavaScript, are passed by value. That one also prints zero twice because Go structs are also passed by value, unlike JavaScript objects. Inc gets and modifies a copy of O. If we actually want to modify the O for main, we need to pass its address, changing inc to accept a pointer denoted by the star here. And then it actually prints zero and one.

But what if all we have is a pointer to something and we want to pass it to a function, but we want to make sure it doesn't mess with it? We can't rely on reading the body of the function to make sure it doesn't mess with it. The body may change at any time, it may be provided at runtime by some fancy loading mechanism. All we know is the function's signature.

Now we've seen in JavaScript we could freeze the object before passing it. Go has a much simpler object model and just doesn't allow that. What's typically done in this case is to clone the object, so that some external func operates on that clone rather than the original, again, like we've done in JavaScript. And because structs are implicitly cloned, all we have to do here is to dereference our pointer by using, again, the star operator.

## The Deep Clone Problem

But you know my JavaScript's bad deep clone function from earlier? I've been wondering why I used json.parse for it. The answer is in the name, we need a deep clone, a clone not only of O, but of any objects O might contain, and any objects they might contain, and so on and so forth. If we use the object spread operator, three dots inside of a pair of curly brackets, that spreads all of O's fields into a new object, then we'd get a shallow clone. And it wouldn't take much to demonstrate that we're still able to mutate parts of O. That code prints 0 and 1 because even though we have created a copy of O, we now have two copies of O, they both point to the same copy of S.

Writing a decent deep clone in JavaScript is actually fairly tricky. What do you do with cycles? What if S contains O, which contains S, which contains O? A naïve deep clone would call itself recursively, resulting in a bigger and bigger stack until the stack overflows and the program stops completely. My dirty round trip through JSON solution is pretty bad and will choke on things like dates and other custom user types, but at least it detects and rejects cycles.

Now is shallow versus deep cloning a problem in Go? Of course it is, because dereferencing a struct with the star operator only creates a shallow copy. So we have the exact same problem. That program prints zero and one, because even though we've created a copy of the outer struct, we haven't created a copy of the inner struct.

There are quality deep clone implementations in Go available, just like for JavaScript, and as of Go 1.18, those clone functions can be generic, so they can return the type you pass in instead of using reflection voodoo and returning an empty. A quick read of the README for GoClone will hopefully discourage you from rolling your own. They mention special handling for reference cycles, which are only handled by a separate clone.slowly method. Arenas, an alternative memory allocation strategy introduced in Go 1.20—I actually have zero experience with that. Pointer types that are actually scalar values like time.time, pointer types that are actually enum values like elliptic.curve, value types that cannot be copied like sync.mutex, atomic pointer—have we stopped pretending that Go is simple already? Or are we still kind of entertaining the fantasy?

## What About C and C++?

But enough about garbage collected languages. What about languages like C and C++ that make you think about memory and have a const keyword? If a function takes a reference to const s, can you trust it not to mess with s?

Of course not. That's not what const is for, you silly goose. We cannot trust the function signature. ConstCast will gladly remove any pretense of constness, allowing us to mutate memory that really should not be mutated. There is no such thing as safe C and unsafe C. There's no boundary to protect us from doing clearly nonsensical things like this. Even the best static analyzers let things through because the language is, at its core, tragically permissive.

The story in the C++ language is similar. A pointer to const S can have its constness cast away frighteningly easily. We can add more const, but it'll only prevent s from being reassigned, which wouldn't change at all whether or not we're allowed to mutate its fields, its contents.

C and C++ can never win at this game, because they're inherently unsafe. When you start from something lax, trying to make it correct by adding on layer after layer of static analysis is like playing whack-a-mole. No matter how many bugs you squash, there's always another one hiding.

I'm not arguing we should throw everything away. The teams that are carefully sifting through the piles of C and C++ we all rely on are absolute troopers, and there is tremendous value in doing that. But those languages should be seen as asbestos, definitely banned from new construction and gradually, very carefully removed from current infrastructure by professionals. After having Rust click for me, I never again want to rely on a human being for catching those bugs. Not me, not someone with fifty years of programming experience, and not the junior developer we just hired.

## Why This Rust Code Makes Me Happy

And that's why I love this Rust code sample so much. The fact that the second call to show is a compile error makes me genuinely happy every time I see it.

And the reason why might be a bit clearer if I make our example a bit more realistic. Now we're not passing around a string, we're passing an open database connection. The signature of the close function in this code lets us know that we're giving up whatever we're passing to it. On the first line of the main function, we own con, it's ours. On the second line we give it to close. And on the third line, we don't have it anymore, and so that's an error. It's not ours to give.

And that's just one of the ways in which Rust lets you encode your intentions, express what a function is and isn't allowed to do with its parameters. There's a lot of vocabulary associated to this. If you study programming language design, you will eventually get into arguments about what this should be called exactly, but in Rust we would call that ownership and move semantics.

## This Isn't New, But Rust Made It Mainstream

Similar ideas have been around for a while. In 1990, Philip Wadler wrote, "Linear types can change the world." Then he waddled away, he waddle, waddle. And he was right. We've had linear Lisp, we've had uniqueness types in the Clean language, we've had single assignment C, Hermes, Cyclone, limited types in the Ada language, and there's certainly a whole range of like what could have been in regards to C++ and its move semantics.

But I will make the careful claim that Rust is the first language to actually take those ideas mainstream. It certainly won't be the last, and I'm looking forward to what's next, of course. For now though, let me try to demonstrate why I like it so much.

## Borrowing Instead of Owning

That code is not the only thing we can do in Rust. We're not giving out ownership of something every time we call a function. We can also borrow it, and that allows us to pass a shared reference to the function. That's enough to make a getter for the connection's name, for example. We're not mutating the connection, we're not taking ownership of it, we just want to read some things from it. A shared reference is enough.

And you'll notice there's no const keyword in that code. We have a const keyword in Rust, but it's for globals and compile-time code execution, not immutability. So exactly like C. Despite the absence of a const keyword, it is absolutely impossible to modify the connection from that getter. The compiler says we cannot assign to c.name, which is behind a shared reference. C is a shared reference, so the data it refers to cannot be written to.

Even if we add nesting like we did in the Go example or the JavaScript example, and like we could have done in the C and C++ example, actually, we still cannot assign to the inner field. We can't escape it. The compiler knows everything. It sees through the whole program, all the types, everything is available at compile time. It is able to check what's going on, and it can see that we're trying to mutate something through a shared reference, which is against the rules. There are ways to allow interior mutability in Rust. More on that later.

## Can We Cheat Like C++?

But what if we feel cheeky? What if we want to try to mutate it anyway? Veralov? Like casting away a const qualifier in C and C++, like we did. Can we do that? We totally can.

Casting a const pointer to a mutable pointer in Rust is allowed, even in safe code. That's totally fine. Using it, however, that's another thing entirely. As soon as we try to assign one of its fields by dereferencing that mutable pointer—still with a star operator—the compiler complains. It says raw pointers may be null, point to zero, or whatever null is defined to be. They may be dangling, they may point to something that used to be allocated but is not allocated anymore. Or unaligned. I'll let you look that one up. They can violate aliasing rules and cause data races. All of these are undefined behavior.

We can still use them, but we have to acknowledge that we've read the disclaimer and wrap our business in an unsafe block. In there, the rules of safe Rust still apply. You still can't magically write past the end of a Vec, for example. But you are also allowed some more dangerous things, like playing with raw pointers, and of course calling other unsafe functions.

With our terrible cheeky idea wrapped in an unsafe block, the code compiles and even runs. Or rather, it ran once on a given day on my machine on a specific version of Rust. But as soon as I turned on optimizations by adding the dash dash release flag to cargo run, it broke. And this isn't specifically a Rust error. That message is from the system memory allocator on macOS, which as we mentioned earlier, keeps track of everything. And notice that we passed to its free function something that, in its opinion, was not currently allocated. Maybe it used to be allocated and it's not anymore. Maybe it never was. It's just not currently allocated.

To be honest, we're lucky this even ran into an assertion. I was expecting a segmentation fault, or a bus error, or just silent corruption. And the explanation is simple. We promised we would uphold the invariants. We promised we wouldn't invoke undefined behavior, and yet we did. So the compiler made some optimizations that would have been perfectly legal if we had held up our part of the bargain and kaboom.

## Undefined Behavior: Rust vs C

And I'm quoting from the Rust Nomicon here. Unlike C, undefined behavior is pretty limited in scope in Rust. All the core language cares about is preventing the following things: dereferencing, using the star operator on dangling or unaligned pointers, breaking the pointer aliasing rules, calling a function with a wrong call ABI, or unwinding from a function with the wrong unwind ABI, causing a data race, executing code compiled with target features that the current thread of execution does not support, and producing invalid values.

Just to give you some perspective, there is no complete list of undefined behavior in C. The closest we have is Annex J.2 of the standard, which lists 221 instances of known undefined behavior.

So undefined behavior in Rust is more restricted, is more rare than in C, which isn't to say that unsafe Rust is easy to write. It still requires being extra careful because all the remaining Rust code relies on that small foundation of unsafe Rust to be correct, and the compiler itself cannot help us with it.

## Enter Miri

That's where Miri, a tool separate from Rustc, but still an official Rust project, comes in. If we run it on our program with cargo miri run, forcing usage of the nightly tool chain with plus nightly, it reports that something weird is going on. In fact, it's pointing out exactly what we're doing wrong. We had a shared reference, ampersand con, and we're making an exclusive reference out of it, so we can write to it. That's undefined behavior.

Quoting from the reference, the bytes pointed to by a shared reference, including transitively through other references—that's important, that takes care of the nesting, both shared and mutable—and boxes are immutable. We can fix our code by updating the signature of get_con_name to take an exclusive reference instead, marked by the mut keyword—mut for mutable—which in turn lets us remove one of the casts.

Meanwhile, at the call site in the main function, we now have to make the con binding—that's what we call variables—we have to make the con binding mutable with let mut, and we have to borrow it mutably with ampersand mut to pass it to get_con_name.

This new version of the program runs perfectly well in debug and in release. Even Miri is happy with it. Our code still has an unsafe block, but that block is no longer invoking undefined behavior. Through the power of being really careful, and also Miri, our program actually is memory-safe.

And that's why some people think that the unsafe keyword is a misnomer. What's inside of there is not inherently unsafe. It is simply doing things that the compiler cannot check. "Bro," or "hold my beer." But it's a bit late to change it now.

It's worth noting that the unsafe block is now completely pointless since we can achieve the exact same thing in safe Rust, like so. That's what exclusive references are made for, mutating things. Unsafe code is harder to write, it's more dangerous, it requires careful human review. Verification of it is still a work in progress. For example, Tokyo, the async runtime, does weird stuff. So when it's being verified, it enables different code paths just to let Miri understand what the heck it's doing.

In short, if we can write it in safe Rust, then we should.

## Why Ownership and Borrowing Matter

We've seen that taking ownership of some value is helpful to avoid some categories of bugs entirely, like trying to close the same database connection twice. That bug simply cannot happen with this API, no matter how much you try.

We've also seen the ideas of borrowing or borrowing mutably, which give us respectively a shared reference or an exclusive reference. There are programs that make sense outside of this constraint, but in Rust, the fundamental idea is aliasing XOR mutability, or AXM. You can either have several references pointing to the same thing—that's aliasing, that's why we call them shared references—or you can mutate the thing, but you can never do both at the same time.

This program is silly. It's not doing anything useful, but it's perfectly correct. The compiler has no issues with it. That one, however, is not correct. We cannot borrow con mutably more than once at a time. If there existed multiple mutable references to con, then those could be passed to different threads, which could then result in data races, the same value being modified by multiple threads at the same time, or even written to by one thread and read by another thread at the same time. This could in turn result in memory corruption, which could be exploited by attackers to gain access to sensitive systems.

This is not a hypothetical, by the way, just like putting on a safety belt is not superstition. People crash their cars all the time. We know what happens when they do. Similarly, we know how people break into servers. Sometimes it's social engineering, and sometimes it's a buffer overflow.

You're looking at the infamous November 2022 memo from the National Security Agency about software memory safety that ends with the NSA advising organizations to move away from C, C++, and assembly to memory safe languages. As you can imagine, this was well received and made no one angry.

## When the Borrow Checker Gets Confused

What about this program? Is this program okay? That one's a toughie. Although we are technically not borrowing it mutably more than once at a time, the compiler cannot prove that. It simply isn't able to analyze what's going on here. There's not enough information encoded in the source to let the compiler know that actually calling clear ends the lifetime of the mutable borrow from earlier.

In fact, if it were able to prove that, that means it would have to keep track of all the individual lifetimes of all the elements ever inserted into the Vec at compile time, which would severely limit the kind of programs you can write in such a language.

That slightly adjusted version would be perfectly fine. If we get the mutable reference back by popping it out of the Vec, then we can push it back in as many times as we want. But not the original version that calls vec.clear.

## The Borrow Checker Shapes Your Code

The limitations of the borrow checker directly influence the way our code is structured. This is a hard pill to swallow when you come from a language like C and you're not used to rejection. A C compiler concerns itself with whether the program is well formed enough to generate machine code from it. Not whether it makes any sense, although that's hard in any language, but also not whether it's memory safe at all.

By comparison, the Rust compiler rejects an infinity of programs that are memory safe and useful, but that it simply isn't able to verify as such. There is work being done on the next generation of borrow checking within the Rust project, which I'm excited about.

But before I leave you, I'd like to point out that when the borrow checker gets in the way—and it does—there are escape hatches without resorting to unsafe Rust. I always see this freaking myth. Rust developers don't habitually use unsafe Rust to bend the rules in a couple places because that defeats the whole thing. You use unsafe Rust to build low level primitives and then build safe abstractions on top of that. That's the whole point. That's how it's built.

## Escape Hatches: Runtime Checks

If you need an escape hatch, you can, for example, defer some borrow checking to the runtime through reference counted cells. In this case, it's an Rc RefCell. That works for single-threaded code, and it's reasonably cheap. Runtime checks will ensure that our code is in fact actually abiding by AXM.

This is worse than borrow checking. Borrow checking we pay for only at compile time, and at runtime it's zero cost. That's what zero cost abstraction means. Whereas runtime checks are paid for every time we call get_mut or get, but it allows complicated usage patterns that the borrow checker cannot check.

Arenas are another way to work around this. You basically index into a big array of things. A quick search on lib.rs should give you inspiration. There's a bunch of different crates providing different APIs to do this.

And of course, there are other useful data structures that can be built on top of unsafe code, verified carefully, and then used from safe code without risking undefined behavior. We're not limited to what the standard library gives us. For example, the im crate provides immutable data structures, and there is a variety of small strings crates that store character data inline whenever possible when the string is small enough.

## Multithreaded Programs

In multithreaded programs, the Rc RefCell often becomes an Arc Mutex. Arc is the atomic—A for atomic—version of Rc. It uses more expensive synchronization primitives, but it can be sent across threads without causing data races. As for Mutex, it differs from RefCell in that instead of returning an error if something is already borrowed, it'll simply wait for that thing not to be borrowed anymore.

Of course, this can end up causing deadlocks, where two threads end up waiting for each other to unlock some mutex, a situation which doesn't cause memory unsafety but is annoying in any language, really, and has solutions—parking lot ships an experimental deadlock detector, for example.

## Complexity That Encodes Reality

This complexity, all the different types, can be intimidating at first. After all, we don't see it in garbage-collected languages like JavaScript or Go, or system languages like C. C++ has a plethora of pointer types, but then you still have to be really careful.

But this complexity is simply a way to encode the reality of dealing with data in a multithreaded environment, a way that can be checked at compile time before the program even gets a chance to run.

The alternative proposed by C and C++ is to find out, maybe, if by chance the operating system allocator or some fuzzer or some sanitizer catches it. "Static analysis allows all of the code to be examined, but can generate a considerable number of false positives. Dynamic analysis can only identify issues with code that is on the execution path when the tool is run, so code coverage is also an issue. Neither static nor dynamic analysis can make non-memory safe code totally memory safe."

And the alternative proposed by languages like JavaScript and Go is to find out at runtime when the error actually occurs. This means paying for checks anytime you do anything, and also means that it's really hard to feel confident about a piece of code, even with a lot of tests written up front, even if it's been running in production for a while, because everything is so open ended, anything could happen. It's like starting with an infinite block of marble and trying to chisel away all the parts that aren't your program.

## Assembling Machinery

Writing Rust is more like assembling machinery. If the pieces don't fit, then they don't fit. And that's what type systems are for, to define the shape of things. Manufacturing new pieces is a clearly separate activity from assembling existing pieces together. And the latter can be a frustrating experience when it's this close and it can lead you to revise your initial design.

Just like Rust forces you to design your program differently, organizing data by when it's mutated rather than by theme or vibe or cache. The more experience you have with a loose language like C and C++, the longer it takes to accept the constraint. It usually takes people a few tries to get comfortable with Rust, but when it clicks, you get not only memory safety, but more correct programs.

When you manage to make the type system work with you rather than against you, you can build things that would be wildly irresponsible to write in C or C++.

And that's the promise of Rust.
