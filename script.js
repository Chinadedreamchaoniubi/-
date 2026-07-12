document.addEventListener("DOMContentLoaded", () => {
  const actionButton = document.getElementById("actionButton");
  const message = document.getElementById("message");
  let clickCount = 0;

  if (!actionButton || !message) {
    return;
  }

  actionButton.addEventListener("click", () => {
    clickCount += 1;
    message.textContent = `你已点击按钮 ${clickCount} 次！`;
    message.style.color = "#a5d8ff";
    actionButton.textContent = "再点一次";
  });
});
