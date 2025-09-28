const msg = document.getElementById("msg")

let val = 0

function decrease() {
    val -= 1
    msg.textContent = val
    return val
}
function reset() {
    val = 0
    msg.textContent = val
    return val
}
function increase() {
    val += 1
    msg.textContent = val
    return val
}