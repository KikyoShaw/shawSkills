/**
 * p5.js 算法组织参考。
 * 维护说明：补齐默认调色板、重建流程与模拟步数约定。
 *
 * 展示参数、播种、生命周期、实体和工具函数的职责，不限定作品图案。
 * initializeEntities 与 drawArtwork 是待填的创作入口。
 * 参考需要的部分并内联到作品 HTML，不与 viewer.html 作为两个脚本同时加载。
 */

// 1. 参数：按作品需要定义，和交互控件、重置入口保持一致。
let params = {
    seed: 12345,
    colorPalette: ['#d97757', '#6a9bcc', '#788c5d']
    // 可加入数量、尺度、速度、概率、比例、角度或阈值。
};
let entities = [];
let simulationStep = 0;

// 2. 播种：在创建随机初始状态前调用，重建时使用相同种子。
function initializeSeed(seed) {
    randomSeed(seed);
    noiseSeed(seed);
}

// 3. 生命周期：示例为静态作品；动画应由实际算法决定循环与停止条件。
function setup() {
    pixelDensity(1);
    createCanvas(1200, 1200);
    noLoop();
    regenerate();
}

function draw() {
    drawArtwork();
    simulationStep++;
}

function initializeEntities() {
    // 按当前参数创建实体、网格、场或其他初始状态。
    // 需要随机变化时使用 random()、noise()，保持调用次序可复现。
}

function drawArtwork() {
    // 静态作品在此绘制生成结果；动画每次调用推进并绘制一个模拟步。
    // 使用 simulationStep 表达可重置时间，不依赖墙钟时间或全局 frameCount。
}

// 4. 实体：适用于粒子、个体、单元或节点；无需多个实体时可直接使用函数。
class Entity {
    constructor() {
        // 定义位置等初始属性；这里的 random() 使用初始化阶段设置的种子。
    }

    update() {
        // 更新物理状态、行为规则或邻居相互作用。
    }

    display() {
        // 绘制当前状态；与更新逻辑分开，便于明确演化步数。
    }
}

// 5. 参数更新与重建。
function updateParameter(paramName, value) {
    // 此处只赋值；从 DOM 接入时先转换类型，再选择即时更新或完整重建。
    params[paramName] = value;
}

function regenerate() {
    initializeSeed(params.seed);
    entities = [];
    simulationStep = 0;
    background(250, 249, 245);
    initializeEntities();
    redraw();
    // 动画改用 loop() 恢复绘制，并清理作品另外持有的累计状态。
}

// 6. 工具函数：只移植作品真正使用的部分，并遵守各自输入前提。

// 六位十六进制颜色，可带 #；其他格式返回 null。
function hexToRgb(hex) {
    const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
    return result ? {
        r: parseInt(result[1], 16),
        g: parseInt(result[2], 16),
        b: parseInt(result[3], 16)
    } : null;
}

// 调色板须非空，index 为非负整数。
function colorFromPalette(index) {
    return params.colorPalette[index % params.colorPalette.length];
}

// 输入区间须非零；不自动将结果限制在输出区间。
function mapRange(value, inMin, inMax, outMin, outMax) {
    return outMin + (outMax - outMin) * ((value - inMin) / (inMax - inMin));
}

// t 由调用者保持在 0～1。
function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

// max 为正数；这是越界后回到另一端的行为，不保留越界余量。
function wrapAround(value, max) {
    if (value < 0) return max;
    if (value > max) return 0;
    return value;
}

// 7. 常见绘制方法：由理念决定是否采用，不作为图案菜单。
function fadeBackground(opacity) {
    fill(250, 249, 245, opacity);
    noStroke();
    rect(0, 0, width, height);
}

function getNoiseValue(x, y, scale = 0.01) {
    return noise(x * scale, y * scale);
}

function vectorFromAngle(angle, magnitude = 1) {
    return createVector(cos(angle), sin(angle)).mult(magnitude);
}

// 8. 导出当前画布；动画需要固定步数导出时，由作品另行组织生成与导出时机。
function exportImage() {
    saveCanvas('generative-art-' + params.seed + '-step-' + simulationStep, 'png');
}

// 性能与资源：
// - 复用实体和预计算结果，避免每帧重建完整数组或重复计算不变的场。
// - 大量邻居交互先判断是否需要空间索引；递归与轨迹存储要有明确边界。
// - 粒子、画布、监听和动画循环的生命周期应与作品一致。
// - 需要观察帧率或剖析瓶颈时沿用已有运行授权，不凭源码声称达到某个帧率。
// - 相同种子还需相同参数、尺寸、依赖版本、随机调用次序和模拟步数。
