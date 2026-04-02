// 获取输入框和所有下拉菜单元素
const dropdownInput = document.getElementById('dropdownInput');
const dropdown1 = document.getElementById('myDropdown1');
const dropdown2 = document.getElementById('myDropdown2');
// 页面加载时默认显示“语种类”对应的分类
updateSubcategories('语种类');
// 点击输入框时显示所有下拉菜单
dropdownInput.onclick = function () {
    dropdown1.style.display = 'block';
    dropdown2.style.display = 'block';
};
// 点击一级下拉菜单的链接时，更新二级下拉菜单内容
dropdown1.addEventListener('click', function (event) {
    event.stopPropagation(); // 阻止事件冒泡
    if (event.target.tagName === 'A') {
        event.preventDefault(); // 阻止默认行为
        const selectedCategory = event.target.textContent;
        updateSubcategories(selectedCategory);
    }
});
// 点击二级下拉菜单的链接时，将文本填入输入框
dropdown2.addEventListener('click', function (event) {

    if (event.target.tagName === 'A') {
        event.preventDefault(); // 阻止默认行为
        dropdownInput.value = event.target.textContent; // 填入选中的文本
        dropdown1.style.display = 'none'; // 隐藏一级下拉菜单
        dropdown2.style.display = 'none'; // 隐藏二级下拉菜单
    }
});
// 点击其他地方时隐藏所有下拉菜单
window.onclick = function (event) {
    if (!event.target.matches('.input-field')) {
        dropdown1.style.display = 'none';
        dropdown2.style.display = 'none';
    }
};

function updateSubcategories(selectedCategory) {
    const subcategories = subcategoriesByCategory[selectedCategory] || [];
    // 清空二级分类下拉菜单
    dropdown2.innerHTML = '';
    subcategories.forEach(function (subcategory) {
        // 创建新的 li 元素并添加到下拉菜单中
        const link = document.createElement('a');
        link.href = '#';
        link.textContent = subcategory;
        dropdown2.appendChild(link);
    });
}

//检查输入框中的值是否在subcategoriesByCategory字典中的值里
// 监听输入框的变化
dropdownInput.addEventListener('input', function () {
    // 获取输入框的值
    const inputValue = this.value;

    // 检查输入框的值是否在subcategoriesByCategory字典中的值里
    let isValid = false;
    for (const category in subcategoriesByCategory) {
        if (subcategoriesByCategory[category].includes(inputValue)) {
            isValid = true;
            break;
        }
    }
    // 如果输入的值不在字典中，弹出警告框提醒用户
    if (!isValid) {
        alert('输入的内容必须为下拉菜单中的选项！');
    }
});

// 按钮禁止提交
// 获取textarea和按钮元素
const textArea = document.getElementById('id_resign_remark');
const submitBtn = document.getElementById('submitBtn');
const statusSelect = document.getElementById("id_status");
// 监听下拉菜单变化
if (statusSelect.value === "11") {
    submitBtn.disabled = true; // 禁用按钮
}
statusSelect.addEventListener("change", function () {
    if (statusSelect.value === "11") {
        submitBtn.disabled = true; // 禁用按钮
    } else {
        submitBtn.disabled = false; // 启用按钮
    }
});
// 监听textarea的输入事件
textArea.addEventListener('input', function () {
    // 检查输入字符数
    if (textArea.value.length < 10) {
        submitBtn.disabled = true; // 禁用按钮
    } else {
        submitBtn.disabled = false; // 启用按钮
    }
});

// 电话与邮箱格式检查
document.addEventListener("DOMContentLoaded", function () {
    const emailInput = document.getElementById("id_email");

    emailInput.addEventListener("blur", function () {
        const emailValue = emailInput.value;
        // 正则表达式：验证邮箱格式
        const emailPattern = /^[^@]+@[^@]+\.[^@]+$/;

        // 验证邮箱
        if (!emailPattern.test(emailValue)) {
            alert("邮箱格式不正确，请重新输入！");
        }
    });

    const phoneInput = document.getElementById("id_phone_number");

    phoneInput.addEventListener("blur", function () {
        const phoneValue = phoneInput.value;
        // 正则表达式：只允许11位数字
        const phonePattern = /^\d{11}$/;

        // 验证电话号码
        if (!phonePattern.test(phoneValue)) {
            alert("电话号码格式不正确，请重新输入！");
        }
    });
});

// 离职评价是否显示
document.addEventListener("DOMContentLoaded", function () {
    const statusSelect = document.getElementById("id_status");
    const resignRemarkContainer = document.getElementById("resignRemarkContainer");
    // 监听下拉菜单变化
    statusSelect.addEventListener("change", function () {
        if (statusSelect.value === "11") {
            resignRemarkContainer.style.display = "block flex"; // 显示离职评价
        } else {
            resignRemarkContainer.style.display = "none"; // 隐藏离职评价
        }
    });
});