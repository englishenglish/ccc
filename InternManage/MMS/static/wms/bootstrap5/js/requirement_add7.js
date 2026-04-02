document.addEventListener('DOMContentLoaded', function() {
    const modal = document.getElementById('myModal');
    const submitButton = modal.querySelector('.submit'); // "确定"按钮

    submitButton.addEventListener('click', function(event) {
        const inputFields = modal.querySelectorAll('.input-field, .ivu-input'); // 获取所有输入框和文本区域
        let allFilled = true; // 默认假设所有输入框都已填充
        let emptyFields = []; // 用于存储未填写输入框的标签名

        // 遍历所有输入框，检查是否有空的
        inputFields.forEach(function(input) {
            if (input.type !== 'submit' && input.value.trim() === '') { // 排除提交按钮且检查输入框是否为空
                allFilled = false; // 有输入框为空
                // 获取输入框对应的标签元素
                const label = modal.querySelector(`label[for="${input.id}"]`);
                if (label) {
                   // 使用 replace() 方法移除所有冒号
               const labelText = label.innerText.replace(/:/g, ''); // 假设冒号使用的是中文的“：”
               emptyFields.push(labelText);
                }
            }
        });

        if (!allFilled) {
            // 显示提示信息
            alert('请填写以下输入框：\n' + emptyFields.join('\n')); // 提示未填输入框的标签名
            event.preventDefault(); // 阻止提交
        } else {
            // 所有输入框都有值，可以继续提交逻辑
            // 添加表单提交的逻辑
        }
    });
});