document.addEventListener("DOMContentLoaded", function () {
  // DOM 元素
  const videoUploadArea = document.getElementById("videoUploadArea");
  const videoFileInput = document.getElementById("videoFile");
  const videoFileName = document.getElementById("videoFileName");
  const videoPlayer = document.getElementById("videoPlayer");
  const videoPlaceholder = document.getElementById("videoPlaceholder");

  const gsrUploadArea = document.getElementById("gsrUploadArea");
  const gsrFileInput = document.getElementById("gsrFile");
  const gsrFileName = document.getElementById("gsrFileName");

  const ecgUploadArea = document.getElementById("ecgUploadArea");
  const ecgFileInput = document.getElementById("ecgFile");
  const ecgFileName = document.getElementById("ecgFileName");

  const processBtn = document.getElementById("processBtn");
  const playPauseBtn = document.getElementById("playPauseBtn");
  const playPauseIcon = document.getElementById("playPauseIcon");
  const playPauseText = document.getElementById("playPauseText");

  const gsrChartPlaceholder = document.getElementById("gsrChartPlaceholder");
  const ecgChartPlaceholder = document.getElementById("ecgChartPlaceholder");
  const gsrChart = document.getElementById("gsrChart");
  const ecgChart = document.getElementById("ecgChart");



  // 存储上传的文件
  let uploadedFiles = {
    video: null,
    gsr: null,
    ecg: null,
  };


  //进度条交互逻辑 
  //获取元素
  const painLevelBar = document.getElementById('painLevelBar');
  const painLevelValue = document.getElementById('painLevelValue');

  // 定义更新进度条的函数（参数为 0-4 之间的分数）
  function updatePainLevel(score) {
    if (score < 0 || score > 4) {
      console.error('分数必须在 0-4 之间');
      return;
    }
    // 计算宽度百分比
    const percentage = (score / 4) * 100;
    // 更新进度条宽度和数值显示
    painLevelBar.style.width = `${percentage}%`;
    painLevelValue.textContent = score;
  }
  // 初始值为0
  updatePainLevel(0);

// 评估说明
// 获取元素
const showDescBtn = document.getElementById('showDescBtn');
const closeDescBtn = document.getElementById('closeDescBtn');
const confirmBtn = document.getElementById('confirmBtn');
const painDescPopup = document.getElementById('painDescPopup');

// 显示弹窗
showDescBtn.addEventListener('click', () => {
  painDescPopup.classList.remove('hidden');
  // 禁止背景滚动
  document.body.style.overflow = 'hidden';
});

// 关闭弹窗
function closePopup() {
  setTimeout(() => {
    painDescPopup.classList.add('hidden');
    // 恢复背景滚动
    document.body.style.overflow = '';
  }, 200);
}

// 绑定关闭事件
closeDescBtn.addEventListener('click', closePopup);
confirmBtn.addEventListener('click', closePopup);

// 点击弹窗外部关闭
painDescPopup.addEventListener('click', (e) => {
  if (e.target === painDescPopup) {
    closePopup();
  }
});
  
  
  // 存储解析后的数据
  let chartData = {
    time: [],
    gsr: [],
    ecg: [],
    // 动态展示相关配置
    windowSize: 500, // 一次展示的数据点数量
    currentPosition: 0, // 当前展示的起始位置
    isPlaying: false, // 是否正在动态播放
    interval: null, // 定时器
    speed: 50, // 滚动速度
  };

  // 图表实例
  let chartInstances = {
    gsr: null,
    ecg: null,
  };

  // 导航栏滚动效果
  window.addEventListener("scroll", () => {
    const navbar = document.getElementById("navbar");
    if (window.scrollY > 10) {
      navbar.classList.add("py-2", "shadow-lg");
      navbar.classList.remove("py-3", "shadow-md");
    } else {
      navbar.classList.add("py-3", "shadow-md");
      navbar.classList.remove("py-2", "shadow-lg");
    }
  });

  // 视频上传逻辑
  videoUploadArea.addEventListener("click", () => {
    videoFileInput.click();
  });

  videoFileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      uploadedFiles.video = file;
      videoFileName.textContent = file.name;
      videoFileName.classList.remove("hidden");

      const videoURL = URL.createObjectURL(file);
      videoPlayer.src = videoURL;
      videoPlayer.classList.remove("hidden");
      videoPlaceholder.classList.add("hidden");

      checkAllFilesUploaded();
    }
  });

  // GSR文件上传逻辑
  gsrUploadArea.addEventListener("click", () => {
    gsrFileInput.click();
  });

  gsrFileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      uploadedFiles.gsr = file;
      gsrFileName.textContent = file.name;
      gsrFileName.classList.remove("hidden");

      parseGsrFile(file);
      checkAllFilesUploaded();
    }
  });

  // ECG文件上传逻辑
  ecgUploadArea.addEventListener("click", () => {
    ecgFileInput.click();
  });

  ecgFileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      uploadedFiles.ecg = file;
      ecgFileName.textContent = file.name;
      ecgFileName.classList.remove("hidden");

      parseEcgFile(file);
      checkAllFilesUploaded();
    }
  });

  // 检查所有必要文件是否上传
  function checkAllFilesUploaded() {
    const allFilesUploaded = (
      uploadedFiles.video &&
      uploadedFiles.gsr &&
      uploadedFiles.ecg &&
      chartData.time.length > 0 &&
      chartData.gsr.length === chartData.time.length &&
      chartData.ecg.length === chartData.time.length
    );

    // 更新按钮状态（包含计算疼痛等级按钮）
    processBtn.disabled = !allFilesUploaded;
    playPauseBtn.disabled = !allFilesUploaded;
    document.getElementById("submitToBackend").disabled = !allFilesUploaded; // 新增这行
  }


  // 解析GSR数据文件
  function parseGsrFile(file) {
    const reader = new FileReader();

    reader.onload = function (e) {
      try {
        const data = new Uint8Array(e.target.result);
        const workbook = XLSX.read(data, { type: "array" });

        const firstSheetName = workbook.SheetNames[0];
        const worksheet = workbook.Sheets[firstSheetName];
        const jsonData = XLSX.utils.sheet_to_json(worksheet);

        // 清空之前的GSR数据
        chartData.gsr = [];
        // 如果是第一次解析数据，初始化时间轴
        const isFirstLoad = chartData.time.length === 0;
        if (isFirstLoad) {
          chartData.time = [];
        }

        jsonData.forEach((row) => {
          const time = row.time || row.Time || row["time"];
          const gsr = row.gsr || row.Gsr || row["GSR"];

          if (time !== undefined && gsr !== undefined) {
            if (isFirstLoad) {
              chartData.time.push(Number(time));
            }
            chartData.gsr.push(Number(gsr));
          }
        });

        if (chartData.gsr.length === 0) {
          alert("GSR文件格式不正确，请确保包含time和gsr列");
          return;
        }

        console.log("GSR数据解析成功，共", chartData.gsr.length, "个数据点");
        checkAllFilesUploaded();
      } catch (error) {
        console.error("解析GSR文件出错:", error);
        alert("解析GSR文件出错，请检查文件格式");
      }
    };

    reader.readAsArrayBuffer(file);
  }

  // 解析ECG数据文件
  function parseEcgFile(file) {
    const reader = new FileReader();

    reader.onload = function (e) {
      try {
        const data = new Uint8Array(e.target.result);
        const workbook = XLSX.read(data, { type: "array" });

        const firstSheetName = workbook.SheetNames[0];
        const worksheet = workbook.Sheets[firstSheetName];
        const jsonData = XLSX.utils.sheet_to_json(worksheet);

        // 清空之前的ECG数据
        chartData.ecg = [];
        // 如果是第一次解析数据，初始化时间轴
        const isFirstLoad = chartData.time.length === 0;
        if (isFirstLoad) {
          chartData.time = [];
        }

        jsonData.forEach((row) => {
          const time = row.time || row.Time || row["time"];
          const ecg = row.ecg || row.Ecg || row["ECG"];

          if (time !== undefined && ecg !== undefined) {
            if (isFirstLoad) {
              chartData.time.push(Number(time));
            }
            chartData.ecg.push(Number(ecg));
          }
        });

        if (chartData.ecg.length === 0) {
          alert("ECG文件格式不正确，请确保包含time和ecg列");
          return;
        }

        console.log("ECG数据解析成功，共", chartData.ecg.length, "个数据点");
        checkAllFilesUploaded();
      } catch (error) {
        console.error("解析ECG文件出错:", error);
        alert("解析ECG文件出错，请检查文件格式");
      }
    };

    reader.readAsArrayBuffer(file);
  }

  // 处理并展示按钮点击事件
  processBtn.addEventListener("click", () => {
    // 检查数据长度是否匹配
    if (
      chartData.time.length !== chartData.gsr.length ||
      chartData.time.length !== chartData.ecg.length
    ) {
      alert("GSR和ECG数据点数量不匹配，请检查文件");
      return;
    }

    // 初始化图表（只展示初始窗口的数据）
    initCharts();

    // 自动播放视频
    videoPlayer.play().catch((error) => {
      console.log("自动播放失败，可能是浏览器限制:", error);
    });

    // 滚动到展示区域
    document.querySelector(".grid.md\\:grid-cols-3").scrollIntoView({
      behavior: "smooth",
    });
  });

  // 初始化图表（只展示初始窗口）
  function initCharts() {
    // 显示图表容器
    gsrChartPlaceholder.classList.add("hidden");
    gsrChart.classList.remove("hidden");
    ecgChartPlaceholder.classList.add("hidden");
    ecgChart.classList.remove("hidden");

    // 初始展示前windowSize个数据点
    const initialTime = chartData.time.slice(0, chartData.windowSize);
    const initialGsr = chartData.gsr.slice(0, chartData.windowSize);
    const initialEcg = chartData.ecg.slice(0, chartData.windowSize);

    // 创建初始图表
    createChart(gsrChart, initialTime, initialGsr, "Time-GSR 图表", "#10B981");
    createChart(ecgChart, initialTime, initialEcg, "Time-ECG 图表", "#8B5CF6");
  }

  // 开始/暂停动态展示
  playPauseBtn.addEventListener("click", () => {
    if (chartData.isPlaying) {
      // 暂停
      clearInterval(chartData.interval);
      chartData.isPlaying = false;
      playPauseIcon.classList.remove("fa-pause");
      playPauseIcon.classList.add("fa-play");
      playPauseText.textContent = "继续动态展示";
    } else {
      // 开始/继续
      chartData.isPlaying = true;
      playPauseIcon.classList.remove("fa-play");
      playPauseIcon.classList.add("fa-pause");
      playPauseText.textContent = "暂停动态展示";

      // 启动定时器，定时更新图表
      chartData.interval = setInterval(updateCharts, chartData.speed);
    }
  });

  // 更新图表数据
  function updateCharts() {
    // 计算下一个展示位置
    chartData.currentPosition += 1;

    // 如果到达数据末尾，循环播放
    if (
      chartData.currentPosition + chartData.windowSize >
      chartData.time.length
    ) {
      chartData.currentPosition = 0;
    }

    // 截取当前窗口的数据
    const endPosition = chartData.currentPosition + chartData.windowSize;
    const currentTime = chartData.time.slice(
      chartData.currentPosition,
      endPosition
    );
    const currentGsr = chartData.gsr.slice(
      chartData.currentPosition,
      endPosition
    );
    const currentEcg = chartData.ecg.slice(
      chartData.currentPosition,
      endPosition
    );

    // 更新图表
    updateChartData(gsrChart, currentTime, currentGsr);
    updateChartData(ecgChart, currentTime, currentEcg);
  }

  // 更新单个图表的数据
  function updateChartData(canvas, xData, yData) {
    const chart =
      canvas.id === "gsrChart" ? chartInstances.gsr : chartInstances.ecg;
    if (chart) {
      // 更新数据
      chart.data.labels = xData;
      chart.data.datasets[0].data = yData;

      // 动态调整X轴范围，使图表滚动
      chart.options.scales.x.min = Math.min(...xData);
      chart.options.scales.x.max = Math.max(...xData);

      // 刷新图表
      chart.update("none"); // 关闭默认动画，使滚动更流畅
    }
  }

  // 创建图表
  function createChart(canvas, xData, yData, label, color) {
    // 销毁已有图表
    if (canvas.id === "gsrChart" && chartInstances.gsr) {
      chartInstances.gsr.destroy();
    } else if (canvas.id === "ecgChart" && chartInstances.ecg) {
      chartInstances.ecg.destroy();
    }

    // 创建新图表
    const ctx = canvas.getContext("2d");
    const newChart = new Chart(ctx, {
      type: "line",
      data: {
        labels: xData,
        datasets: [
          {
            label: label,
            data: yData,
            borderColor: color,
            backgroundColor: `${color}20`,
            borderWidth: 1.5, // 数据量大时线条细一点更清晰
            pointRadius: 0, // 隐藏点，避免卡顿
            tension: 0.2,
            fill: true,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false, // 初始动画关闭，避免数据量大时卡顿
        scales: {
          x: {
            title: {
              display: true,
              text: "Time(ms)",
            },
            min: Math.min(...xData),
            max: Math.max(...xData),
          },
          y: {
            title: {
              display: true,
              text: label.split("-")[1],
            },
            // 自动适配Y轴范围，避免数据波动被压缩
            suggestedMin: Math.min(...yData) * 0.9,
            suggestedMax: Math.max(...yData) * 1.1,
          },
        },
        plugins: {
          legend: {
            position: "top",
          },
          tooltip: {
            mode: "index",
            intersect: false,
          },
        },
        interaction: {
          mode: "nearest",
          axis: "x",
          intersect: false,
        },
      },
    });

    // 保存图表实例
    if (canvas.id === "gsrChart") {
      chartInstances.gsr = newChart;
    } else {
      chartInstances.ecg = newChart;
    }
  }

  // 页面关闭时清理定时器
  window.addEventListener("beforeunload", () => {
    if (chartData.interval) {
      clearInterval(chartData.interval);
    }
  });


  // 计算疼痛等级 
  const submitToBackendBtn = document.getElementById('submitToBackend');
  submitToBackendBtn.addEventListener('click', async () => {
    if (!uploadedFiles.video || !uploadedFiles.gsr || !uploadedFiles.ecg) {
      alert('请先上传所有文件');
      return;
    }

    // FormData 处理、调用后端接口
    const formData = new FormData();
    formData.append('video', uploadedFiles.video);
    formData.append('gsr', uploadedFiles.gsr);
    formData.append('ecg', uploadedFiles.ecg);

    try {
  // 显示加载状态（按钮文字变成"计算中..."）
  submitToBackendBtn.innerHTML = '<i class="fa fa-spinner fa-spin mr-2"></i>计算中...';
  submitToBackendBtn.disabled = true;

  // 创建FormData对象，把上传的文件打包发给后端
  const formData = new FormData();
  formData.append('video', uploadedFiles.video);  // 视频文件
  formData.append('gsr', uploadedFiles.gsr);      // GSR文件
  formData.append('ecg', uploadedFiles.ecg);      // ECG文件

  // 发送请求到后端的/calculate_pain_level接口（和app.py里的路由对应）
  const response = await fetch('/calculate_pain_level', {
    method: 'POST',  // 用POST方法发送文件
    body: formData   // 发送打包好的文件数据
  });

  // 检查后端是否正常响应（状态码200-299为成功）
  if (!response.ok) {
    throw new Error(`服务器出错了，状态码：${response.status}`);
  }

  // 解析后端返回的结果（JSON格式）
  const result = await response.json();

  // 检查结果里是否有pain_level字段（防止后端返回格式错误）
  if (result.pain_level === undefined) {
    throw new Error('后端返回的数据格式不正确，没有找到疼痛等级');
  }

  // 更新页面上的疼痛进度条和等级描述
  updatePainLevel(result.pain_level);
  updatePainDescription(result.pain_level);

} catch (error) {
  // 出错时显示具体错误信息（控制台和弹窗）
  console.error('计算疼痛等级失败:', error.message);  // 控制台打印详细错误，方便调试
  alert(`计算失败：${error.message}\n请检查文件是否正确或后端服务是否正常`);  // 给用户看的提示
} finally {
  // 无论成功还是失败，都恢复按钮状态
  submitToBackendBtn.innerHTML = '<i class="fa fa-send mr-2"></i>计算疼痛等级';
  submitToBackendBtn.disabled = false;
}

  });

  // 根据疼痛等级（0-4）显示对应的描述文字
function updatePainDescription(score) {
  // 获取显示描述的painLevelDesc元素
  const descElement = document.getElementById('painLevelDesc');
  if (!descElement) return;  // 如果页面上没有这个元素，就不执行

  // 疼痛等级对应的描述文字
  const descriptions = [
    "无痛",
    "轻微疼痛",
    "轻度疼痛",
    "中度疼痛",
    "重度疼痛"
  ];

  // 根据分数显示对应的描述（如果分数不在0-4之间，显示未知）
  if (score >= 0 && score <= 4) {
    descElement.textContent = descriptions[score];
    // 给描述文字加颜色（可选）
    descElement.style.color = score === 0 ? 'green' : 
                             score === 1 ? 'green' : 
                             score === 2 ? 'orange' : 
                             score === 3 ? 'orange' : 'red';
  } else {
    descElement.textContent = "未知等级，请重试";
    descElement.style.color = 'gray';
  }
}

});
