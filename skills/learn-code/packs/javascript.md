# Pack: javascript
Status: complete
Languages and tools: JavaScript (browser and Node 22, ES2024)

## Roadmap
Values and logic
- Variables: a labeled box holding a value (visual: view3d variables).
- Data types: the kind of value, like text or numbers.
- Let and const: ways to make boxes that change or stay the same.
- Comparisons: checking if two values match.
- If statements: running code only when a check passes.

Collections and loops
- Arrays: an ordered list of values (visual: view3d list).
- Objects: a collection of properties holding related data.
- While loops: repeating code until a check fails (visual: view3d loop).
- For loops: repeating code a set number of times.

Functions and strings
- Functions: a block of code you name and reuse (visual: view3d stack).
- Return values: the answer a function gives back.
- Arrow functions: a short way to write a function.
- Strings: text wrapped in quotes.
- Template literals: strings that let you insert variables easily.

The DOM and events
- The DOM: the browser model of the webpage.
- Selecting elements: finding a webpage part to change.
- Event listeners: code that waits for a user action like a click.

Async and errors
- Error messages: what the computer says when code breaks.
- Try and catch: handling errors without crashing the program.
- Promises: an object representing a future value.
- Async and await: writing async code that looks regular.
- Fetch: getting data from the network.

Modules and projects
- Modules: splitting code across files.
- Export and import: sharing code between files.
- Node: running JavaScript outside the browser.
- Building a feature: writing code to solve a small problem.

## Symbols
- `=>`, arrow, arrow, function, short way to write a function, `() => {}`
- `...`, spread, spread, operator, expands an array or object, `[...arr]`
- `?.`, optional chaining, optional chain, operator, safely reads nested properties, `obj?.prop`
- `??`, nullish coalescing, nullish fallback, operator, uses the right side if the left is null, `a ?? b`
- `${}`, template literal expression, template variable, string, inserts a value into a string, \`${name}\`
- `===`, strict equality, is exactly equal to, comparison, checks value and type, `1 === 1`
- `==`, loose equality, is loosely equal to, comparison, checks value after forcing types to match, `1 == "1"`
- `!`, logical not, not, operator, flips true to false, `!true`
- `!!`, double not, to boolean, operator, forces a value to true or false, `!!value`
- `&&=`, logical and assignment, and assign, operator, assigns only if true, `a &&= 1`
- `||=`, logical or assignment, or assign, operator, assigns only if false, `a ||= 1`
- `??=`, nullish assignment, nullish assign, operator, assigns only if null or undefined, `a ??= 1`
- `//`, single line comment, comment, comment, ignores text to the end of the line, `// note`
- `/* */`, multi line comment, block comment, comment, ignores a block of text, `/* note */`
- `;`, semicolon, semicolon, syntax, ends a statement (often optional due to ASI), `let x = 1;`
- `#`, private field, private, class, hides a class property, `#name`
- `**`, exponentiation, power of, math, raises a number to a power, `2 ** 3`
- `%`, remainder, modulo, math, gives the remainder of division, `5 % 2`

## Lesson types
- Predict: use for common mistakes like loose equality bugs or context mix-ups.
- Playground: use for writing logic, loops, and functions.
- Order it: use for teaching async order or error handling blocks.
- 3D scene: use for variables, lists, loops, and the call stack.
- Step-through: use for tracing loop execution and function calls.
- Editor task: use for larger projects spanning files like modules.

## Widgets
- playground.js: exists
- view3d.js: exists
- scrubber.js: exists
- boss.js: exists
- dom-preview.js: missing
- fake-network.js: missing

## Real-world anchors
Values and logic
- Remembering a user score in a game.
- Showing a login button if a user is signed out.

Collections and loops
- Holding a list of messages in a chat application.
- Showing a list of products on a shopping page.

Functions and strings
- Reusing code to format a date in multiple places.
- Building a welcome message greeting a user.

The DOM and events
- Making a menu appear when a button is clicked.
- Changing button color when hovered.

Async and errors
- Loading weather data without freezing the page.
- Logging steps to trace a calculation bug.

Modules and projects
- Splitting a large application into a router and views.
- Building a to-do list.

## Common misconceptions
Values and logic
- Confusing `=` (assign) with `===` (compare).
- Expecting `==` to be safe instead of causing type coercion bugs.
- Confusing null and undefined.

Collections and loops
- Creating infinite loops by forgetting to change the condition.
- Assuming an array index starts at 1 instead of 0.
- Copying an object or array with `=` and being surprised that changing the copy also changes the original (both names point to the same object).

Functions and strings
- Forgetting to return a value resulting in undefined.
- Misunderstanding what `this` points to in normal versus arrow functions.
- Using wrong quotes leading to broken template literals.

The DOM and events
- Passing a function call `handleClick()` instead of the function reference `handleClick` to an event listener.
- Running DOM queries before the page loads.

Async and errors
- Putting synchronous code after a fetch and expecting it to wait.
- Silencing errors with empty catch blocks.

Modules and projects
- Mixing up named and default exports.
- Trying to use import statements without setting the script type to module.

## Videos
Trusted channels to search first: freeCodeCamp, Fireship, Web Dev Simplified, The Net Ninja, Kevin Powell (CSS and DOM), MDN on YouTube. Pick one short video per concept at lesson-writing time, and check the video exists and allows embedding before using its id. No video ids are pre-verified here.

## Sources
- [MDN Learn JavaScript](https://developer.mozilla.org/en-US/docs/Learn/JavaScript): backed the teaching order for DOM and async.
- [javascript.info](https://javascript.info/): backed the modules on values, functions, and objects.
- [roadmap.sh JavaScript](https://roadmap.sh/javascript): backed the inclusion of ES2024 features and Node basics.
- [freeCodeCamp JS Curriculum](https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/): backed array and string module structure.
- [Node.js docs: Introduction to Node.js](https://nodejs.org/en/learn/getting-started/introduction-to-nodejs): backed the Node module.
- [Eloquent JavaScript, 4th edition](https://eloquentjavascript.net/): cross-check for the order of values, functions, data structures and async.

Two sources per module: Values and logic, Collections and loops, Functions and strings (javascript.info and MDN Learn); The DOM and events (MDN Learn and Eloquent JavaScript ch. 14 to 15); Async and errors (MDN Learn and javascript.info); Modules and projects (javascript.info and Node.js docs).
