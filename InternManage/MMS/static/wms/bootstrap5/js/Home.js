// 外部的 JavaScript
// 也可以把脚本保存到外部文件中。外部文件通常包含被多个网页使用的代码。
// 外部 JavaScript 文件的文件扩展名是 .js。


// // 登录页面转换
// var isLoggedIn = true; 
// function toggleLoginStatus() {
//   // 判断用户是否已登录
//   if (isLoggedIn) {
//     // 如果用户已登录，显示用户菜单，并隐藏登录按钮
//     document.getElementById('user-menu').style.display = 'block'; // document.getElementById("demo") 是使用 id 属性来查找 HTML 元素的 JavaScript 代码 。
//     document.getElementById('login-buttons').style.display = 'none'; 
//   } else {
//     document.getElementById('user-menu').style.display = 'none'; 
//     document.getElementById('login-buttons').style.display = 'block'; 
//   }
// }
// // 使用 DOMContentLoaded 事件监听器，确保在DOM元素完全加载之后执行函数
// document.addEventListener('DOMContentLoaded', function() {
//   // 调用 toggleLoginStatus 函数以根据登录状态更新页面显示
//   toggleLoginStatus();
// });
