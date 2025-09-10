# app.py
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import graphviz
import re
import os
import xml.etree.ElementTree as ET
import json

app = FastAPI()

os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def mermaid_to_dot(mermaid_code: str) -> str:
    lines = mermaid_code.strip().split('\n')
    dot_lines = [
        'digraph {',
        '    charset="UTF-8";',
        '    bgcolor="transparent";',
        '    node [shape=box, style="rounded,filled", fontname="Segoe UI", fontsize=12, fontcolor="black"];',
        '    edge [fontname="Segoe UI", fontsize=10, fontcolor="white", color="#aaa"];',
        '    graph [fontname="Segoe UI", fontcolor="white"];'
    ]

    node_styles = {}

    for line in lines:
        line = line.strip().rstrip(';')
        if not line:
            continue

        if line.startswith('style '):
            parts = line.split()
            if len(parts) >= 2:
                node_id = parts[1]
                fill_match = re.search(r'fill:([^,]+)', line)
                stroke_match = re.search(r'stroke:([^,]+)', line)
                stroke_width_match = re.search(r'stroke-width:([^,]+)px', line)
                rx_match = re.search(r'rx:(\d+)', line)
                ry_match = re.search(r'ry:(\d+)', line)

                style_dict = {'style': 'filled,rounded', 'fontcolor': 'black'}
                if fill_match:
                    style_dict['fillcolor'] = fill_match.group(1).strip()
                if stroke_match:
                    style_dict['color'] = stroke_match.group(1).strip()
                if stroke_width_match:
                    style_dict['penwidth'] = stroke_width_match.group(1).strip()
                if rx_match and ry_match:
                    style_dict['width'] = '1.2'
                    style_dict['height'] = '0.8'

                node_styles[node_id] = style_dict
            continue

        if line.startswith('graph') or line.startswith('flowchart'):
            continue

        if '-->' in line:
            parts = line.split('-->')
            left = parts[0].strip()
            right = parts[1].strip()
            label_match = re.search(r'\|(.+?)\|', right)
            if label_match:
                label = label_match.group(1)
                right = right.replace(f'|{label}|', '')
                dot_lines.append(f'    {left} -> {right} [label="{label}", fontcolor="white"];')
            else:
                dot_lines.append(f'    {left} -> {right} [fontcolor="white"];')

        elif '--' in line:
            parts = line.split('--')
            left = parts[0].strip()
            right = parts[1].strip()
            dot_lines.append(f'    {left} -- {right} [fontcolor="white"];')

        elif '[' in line and ']' in line:
            node_id = line.split('[')[0].strip()
            text_match = re.search(r'\[(.*?)\]', line)
            if text_match:
                text = text_match.group(1)
                if (text.startswith('"') and text.endswith('"')) or (text.startswith("'") and text.endswith("'")):
                    text = text[1:-1]
                text = text.replace('<br/>', '\\n').replace('<br>', '\\n')
                text = re.sub(r'<b>(.*?)</b>', r'\1', text)
                text = text.replace('"', '\\"')
                dot_lines.append(f'    {node_id} [label="{text}", fontcolor="black"];')

    for node_id, style in node_styles.items():
        style_attrs = ' '.join([f'{k}="{v}"' for k, v in style.items()])
        dot_lines.append(f'    {node_id} [{style_attrs}];')

    dot_lines.append('}')
    return '\n'.join(dot_lines)


def add_node_data_attributes_to_svg(svg_content: str) -> str:
    ET.register_namespace('', "http://www.w3.org/2000/svg")
    ET.register_namespace('xlink', "http://www.w3.org/1999/xlink")

    try:
        root = ET.fromstring(svg_content)
    except Exception:
        return svg_content

    ns = {'svg': 'http://www.w3.org/2000/svg'}

    for g in root.findall('.//svg:g', ns):
        cls = g.get('class', '')
        if 'node' in cls.split():
            title_el = g.find('svg:title', ns)
            node_id = None
            if title_el is not None and title_el.text:
                node_id = title_el.text.strip()
            else:
                txt = g.find('.//svg:text', ns)
                if txt is not None and txt.text:
                    node_id = txt.text.strip().splitlines()[0].strip()

            if node_id:
                safe_id = re.sub(r'\s+', '_', node_id)
                g.set('data-node', node_id)
                g.set('id', f'node-{safe_id}')
                for prim_name in ('rect', 'ellipse', 'polygon', 'path', 'circle', 'text'):
                    for prim in g.findall(f'.//svg:{prim_name}', ns):
                        style = prim.get('style', '')
                        # add pointer events and cursor
                        if 'pointer-events' not in style:
                            style = (style + ';pointer-events:all').lstrip(';')
                        if 'cursor' not in style:
                            style = (style + ';cursor:pointer').lstrip(';')
                        prim.set('style', style)

    new_svg = ET.tostring(root, encoding='unicode')
    return new_svg


def render_mermaid_to_svg(mermaid_code: str) -> str:
    try:
        dot_code = mermaid_to_dot(mermaid_code)
        graph = graphviz.Source(dot_code)
        svg_content = graph.pipe(format='svg').decode('utf-8')
        svg_content = add_node_data_attributes_to_svg(svg_content)
        return svg_content
    except Exception as e:
        error_svg = f'''
        <svg width="400" height="100" xmlns="http://www.w3.org/2000/svg">
            <rect width="100%" height="100%" fill="pink"/>
            <text x="10" y="30" font-family="Arial" font-size="12" fill="red">
                Ошибка: {str(e)}
            </text>
            <text x="10" y="50" font-family="Arial" font-size="12" fill="red">
                Проверьте синтаксис Mermaid
            </text>
        </svg>
        '''
        return error_svg


# Сюда вынесены описания — единый источник для фронтенда
BLOCK_DESCRIPTIONS = {
    "A": {
        "title": "Middle NLP-инженер 😎",
        "content": "Описание:\nНынешняя позиция — инженер по NLP со стабильным бэкграундом в трансформерах, токенизации, fine-tuning и промышленном деплое NLP-моделей.\n\nКлючевые навыки:\n• PyTorch / Hugging Face Transformers\n• Токенизация, transfer learning, адаптация предобученных моделей\n• Экспериментальный цикл: гиперпараметры, валидация, логирование\n• Системы автотестов и CI/CD для ML\n\nТемы / технологии для фиксирования:\n• Архитектуры трансформеров, оптимизации обучения, регуляризация\n• Управление данными (предобработка, балансировка, аугментация)\n• Инструменты отслеживания экспериментов (W&B, MLflow)\n\nПрактические цели/метрики:\n• Сделать 3–5 воспроизводимых репозиториев с чистыми README и примерами\n• Достичь стабильности поставки моделей в прод (низкий MTTR, мониторинг)\n\nРоль в дорожной карте:\nСтартовый узел — исходный набор навыков, которые трансферятся в 3D CV: понимание трансформеров, репликативность экспериментов и инженерные практики."
    },
    "B": {
        "title": "Крепкие Математика и оптимизация📐",
        "content": "Описание:\nСистемный модуль укрепления математического фундамента, необходимого для 3D CV-исследований и разработки новых архитектур.\n\nКлючевые навыки:\n• Линейная алгебра: матрицы, собственные значения, SVD, пространства признаков\n• Численные методы и оптимизация: градиентные методы, LBFGS, Gauss-Newton, Levenberg-Marquardt\n• Теория вероятностей: байесовский анализ, оценивание вероятности, MLE/MAP\n• Стохастическая оптимизация, нормализация градиентов, second-order идеи\n\nТемы / технологии:\n• Homogeneous coordinates, quaternions, Rodrigues' formula\n• Эквивариантность/инвариантность (SE(3), SO(3)), группы и представления\n• Регуляризация и стабилизация обучения (обнуление градиентов, clipping, gradient noise)\n\nПрактические упражнения:\n• Реализация SVD/QR/Cholesky из scratch и их численной устойчивости\n• Анализ сходимости оптимизаторов на задачах по регрессии и SLAM\n\nМетрики прогресса:\n• Решение контрольных задач, воспроизводимость результатов оптимизации\n• Понимание источников ошибок округления и численной нестабильности"
    },
    "C": {
        "title": "3D Математика & Трансформы",
        "content": "Описание:\nУзел, объединяющий математику, специфичную для 3D (геометрия, проекции) и перенос идей трансформеров в 3D-пространство.\n\nКлючевые навыки:\n• Многообразия, нормали, кривизна, дифференциальная геометрия в прикладном виде\n• Camera models: проекция, искажения, калибровка, внутр./внеш. параметры\n• Positional encoding для 3D (spherical harmonics, Fourier features)\n• Архитектуры типа Point Transformer, SE(3)-Transformer\n\nТемы / технологии:\n• Epipolar geometry, essential/fundamental матрица, PnP\n• Представления поворотов: Euler, quaternion, rotation matrices\n• Преобразования между форматами (voxel, point cloud, mesh, implicit)\n\nПрактические проекты:\n• Имплементация базового пайплайна: кадр→объект→система координат→оценка погрешности\n• Эксперименты с positional encodings для 3D-функций\n\nКритерии зрелости:\n• Умение корректно и компактно описать 3D-преобразования в коде\n• Минимальные ошибки при преобразованиях между системами координат"
    },
    "D": {
        "title": "Компьютерная Графика и рендеринг",
        "content": "Описание:\nБазовые принципы компьютерной графики и рендеринга, важные для «понимания» входных 3D-данных и для дифференцируемого рендеринга.\n\nКлючевые навыки:\n• Пайплайн рендеринга: трансформации вершин, растеризация, шейдеры\n• Физически-основанный рендеринг (BRDF, освещение)\n• Принципы работы rasterizers и volume rendering (важно для NeRF)\n\nТемы / технологии:\n• OpenGL / Vulkan базовые концепты (shaders, framebuffers)\n• Рендеры: Mitsuba, PBRT, NVDiffrast, redner\n• Differentiable rendering: реверсивное распространение через рендер\n\nПрактические проекты:\n• Написать простой рендерер/шейдер для ускоренной визуализации точечных облаков\n• Эксперименты с дифференцируемым рендером для оптимизации позиций камер\n\nМетрики:\n• Качество рендеринга (PSNR/SSIM) vs ground truth, производительность (FPS, latency)"
    },
    "J": {
        "title": "Архитектуры виз. моделей (CNN / ViT)",
        "content": "Описание:\nПонимание классических визуальных архитектур как база для адаптации к 3D: сверточные сети, ViT, гибриды.\n\nКлючевые навыки:\n• 2D→3D трансляции (3D свертки, triplane, multi-view fusion)\n• Принципы самого ViT: self-attention, patch embedding, positional encoding\n• Эффективность: мобильные архитектуры, компрессия, quantization\n\nТемы / технологии:\n• 3D convs (sparse convs — MinkowskiEngine), triplane representations, 2D→3D fusion\n• Архитектуры специально для point clouds / mesh / voxel\n\nПрактические проекты:\n• Реализация базового ViT и «перенос» на 3D-представление (patching в 3D)\n• Сравнение performance/compute tradeoffs между 3D CNN и трансформером на 3D задачах\n\nКритерии оценки:\n• Accuracy vs compute (FLOPs), throughput, memory footprint"
    },
    "I": {
        "title": "Трансфер навыков из NLP в 3D",
        "content": "Описание:\nСистематический перенос приёмов и интуиций из NLP (трансформеры, pretraining, fine-tuning) в 3D-контекст.\n\nКлючевые навыки:\n• Pretraining на больших 3D-корпусах: masked modeling, contrastive learning\n• Токенизация/дискретизация 3D (voxels, tokens по триплану, learned codebooks)\n• Transfer learning pipeline: frozen backbones, adapters, prompt-like conditioning\n\nТемы / технологии:\n• Self-supervised подходы: contrastive, masked autoencoders для 3D\n• Cross-modal fusion: text↔3D, image↔3D (multi-modal transformers)\n\nПрактические проекты:\n• Pretrain 3D-MAE на ShapeNet subset, затем fine-tune для классификации\n• Реализация cross-modal retrieval (caption ↔ 3D model)\n\nМетрики успеха:\n• Transfer gain: повышение качества downstream при фиксированном объёме разметки"
    },
    "E": {
        "title": "Типы 3D данных: PointCloud / Mesh",
        "content": "Описание:\nКлассификация и глубокое понимание форматов 3D-данных и их ограничений/преимуществ.\n\nКлючевые навыки:\n• Point clouds: представление, нормализация, происхождение шума\n• Meshes: топология, треугольники, UV-mapping, текстуры\n• Voxels, TSDF, signed-distance fields (SDF), implicit representations\n\nТемы / технологии:\n• Конвертация между репрезентациями и потери, связанные с каждой конверсией\n• Аугментации: subsampling, jitter, random rotations, sim2real методы\n\nПрактические проекты:\n• Реализация наборов утилит для конвертации и визуализации (PLY/OBJ/GLTF)\n• Эксперименты с компрессией и влиянием дискретизации на качество моделей\n\nКритерии зрелости:\n• Быстрая и корректная трансформация форматов без значительных искажений\n• Понимание ошибок, вносимых сенсорами (LiDAR vs RGB-D)"
    },
    "F": {
        "title": "3D-DL Модели (PointNet, DGCNN)",
        "content": "Описание:\nИзучение и реализация основных нейросетевых архитектур для работы с 3D: PointNet, PointNet++, DGCNN, PointTransformer и др.\n\nКлючевые навыки:\n• Local vs global features для облаков точек\n• Graph/edge convs, attention в пространстве точек\n• Sparse convolutions (MinkowskiEngine) для вокселей\n\nТемы / технологии:\n• Архитектуры: PointNet/PointNet++/DGCNN/PointTransformer/PointConv\n• Библиотеки: PyTorch3D, Kaolin, Open3D, MinkowskiEngine\n\nПрактические проекты:\n• Реализация модульной библиотеки: encoder/decoder, loss functions, augmentations\n• Benchmarking: классификация, сегментация, детекция на стандартных датасетах\n\nМетрики:\n• Chamfer distance, IoU, mAP (3D detection), per-class accuracy"
    },
    "H": {
        "title": "MVS / SLAM и геометрия съёмки",
        "content": "Описание:\nКлассические подходы многовидовой реконструкции и SLAM — важны для создания высококачественных 3D-дataset'ов и understanding sensor pipelines.\n\nКлючевые навыки:\n• Multi-view stereo (MVS), structure from motion (SfM), bundle adjustment\n• SLAM: odometry, loop closure, локализация/картирование\n• Camera calibration, distortion models, depth fusion\n\nТемы / технологии:\n• Алгоритмы: SIFT/ORB для feature matching, RANSAC, BA solvers\n• Инструменты: COLMAP, OpenMVG, RTAB-Map\n\nПрактические проекты:\n• Собрать простую MVS-пайплайн и протестировать на наборе изображений\n• Реализовать и сравнить SLAM-pipelines на последовательностях с шумом\n\nМетрики:\n• Точность позы (ATE, RPE), полнота/качество реконструкции (completeness, accuracy)"
    },
    "G": {
        "title": "Нейро-рендеринг и NeRF",
        "content": "Описание:\nГлубокое понимание NeRF-подходов и implicit-representation методов: от volume rendering до ускорений и вариаций.\n\nКлючевые навыки:\n• Volume rendering equation, differentiable sampling, hierarchical sampling\n• Positional encoding, MLP-архитектуры для плотности и цвета\n• Speedups: sparse/neural caching, multi-resolution grids, voxel pruning\n\nТемы / технологии:\n• Variants: mip-NeRF, NeRF-in-the-wild, GANs↔NeRF гибриды, deformable NeRF\n• Инструменты: tiny-cuda-nerf, Instant-NGP, PlenOctrees\n\nПрактические проекты:\n• Реализация минимального NeRF и последующее ускорение (hash, pruned grids)\n• Эксперименты на real-world сцeнах (LLFF, DTU)\n\nМетрики:\n• PSNR/SSIM/LPIPS для рендеринга, скорость рендеринга и память"
    },
    "W": {
        "title": "Продвинутые техники: дифференц.рендер",
        "content": "Описание:\nГлубже о дифференцируемом рендеринге: как делать рендер обратимым и использовать его в обучении.\n\nКлючевые навыки:\n• Differentiable rasterization vs differentiable volume rendering\n• Backprop через visibility, occlusion, soft rasterizers\n• Использование redner/NVDiffrast, интеграция в PyTorch pipeline\n\nТемы / технологии:\n• Gradient estimation for discrete ops: soft-argmax, relaxation techniques\n• Implicit surface optimization via SDFs + differentiable rendering\n\nПрактические проекты:\n• Дифференцируемая оптимизация формы/материалов по фотографии\n• Соединение NeRF с differentiable rasterizer для гибридных задач\n\nКритерии зрелости:\n• Возможность проводить градиентную оптимизацию визуальных параметров сцены"
    },
    "K": {
        "title": "Open-source реализации микропроектов",
        "content": "Описание:\nПрактические микро-проекты с публичным кодом — маршрут к видимости и репутации.\n\nКлючевые навыки:\n• Чистая архитектура репозитория (пример, тест, CI, license)\n• Документация: примеры, colab notebooks, unit tests\n• Семантика релизов: tagging, semantic versioning\n\nТемы / проекты:\n• Мини-NeRF с простым интерфейсом\n• Простая библиотека для point cloud augmentations\n• Baseline для 3D классификации + скрипты для репликации результатов\n\nМетрики успеха:\n• Количество звёзд/форков, issues/PRs, использование в внешних работах\n\nПрактическая рекомендация:\n• Делать 1–2 micro projects каждые 2–3 месяца с качественным README"
    },
    "L": {
        "title": "Портфолио: 3–4 крупных проекта ⭐",
        "content": "Описание:\nСобрать 3–4 глубоко проработанных проекта (research-grade), демонстрирующих владение 3D-CV и pipeline-навыки.\n\nКлючевые навыки:\n• End-to-end проекты: data acquisition → model → evaluation → deployment\n• Репликация экспериментов, приведение baseline'ов\n• Storytelling: читаемый README, короткое видео-демо, визуализации\n\nТипы проектов:\n• NeRF-based novel view synthesis для real scene\n• Point cloud detection/segmentation на индустриальном датасете\n• Pipeline для сканирования и реконструкции сцены (SLAM→MVS→refinement)\n\nКритерии качества:\n• Результаты статистически значимы, есть абляции\n• Код и веса доступны; интерактивный демо-слой (Colab/Streamlit)\n\nМетрики:\n• Количество воспроизведений, цитирования, просмотров/демо-запросов"
    },
    "AC": {
        "title": "Релизы кода<br>и датасетов<br>(репозиторий)",
        "content": "Описание:\nФормальная публикация кода/данных — обязательный атрибут исследователя. Делать это аккуратно и воспроизводимо.\n\nКлючевые навыки:\n• Создание репозиториев с четкими инструкциями по воспроизведению\n• Форматирование данных: README, метаданные, скрипты загрузки\n• Лицензирование и анонимизация данных при необходимости\n\nТемы / процедуры:\n• Semantic versioning, changelogs, release artifacts (weights, configs)\n• Continuous integration: тесты, линтеры, автодеплой demo (GitHub Pages)\n\nПрактические цели:\n• Выпуск минимум 2 релизов с dataset + baseline code для каждого крупного проекта\n\nМетрики:\n• reproducibility score (локальное воспроизведение), кол-во пользователей/клонирований"
    },
    "X": {
        "title": "Репликация SoTA и репродукция",
        "content": "Описание:\nУзел, отвечающий за умение реплицировать чужие работы и критически анализировать их — важнейший навык для research-ролей.\n\nКлючевые навыки:\n• Разбор статей: чтение алгоритмических блоков, понимание предпосылок\n• Воспроизведение: контроль сида, аппаратная спецификация, hyperparam logging\n• Диагностика расхождений: data mismatch, препроцессинг, имплементационные детали\n\nТемы / процедуры:\n• Создание чеклиста репликации (случайные сиды, версии библиотек, аппарат)\n• Re-implementation vs usage of authors' code: tradeoffs\n\nПрактические проекты:\n• Реплицировать 2-3 ключевые статьи в области 3D (baseline + улучшения)\n• Опубликовать заметку о расхождениях и решениях\n\nМетрики:\n• Degree of replication (±% от заявленных метрик), найденные источники рассогласования"
    },
    "M": {
        "title": "Исследовательские навыки: литература, репродукция",
        "content": "Описание:\nРазвитие исследовательского мышления: как формулировать гипотезы, ставить контрольные эксперименты и писать научный текст.\n\nКлючевые навыки:\n• Systematic literature review: построение карт релевантности, gap analysis\n• Экспериментальный дизайн: контроль гиперпараметров, ablation studies\n• Научная письменность: структура статьи, ясность, reproducibility appendix\n\nТемы / практика:\n• Как формировать исследовательский вопрос, измеримые гипотезы\n• Создание репрокодовых пайплайнов и логирование всего эксперимента\n\nКритерии зрелости:\n• Возможность подготовить publishable paper с корректной статистикой\n• Систематическая документация всех принятых решений и гипотез"
    },
    "N": {
        "title": "Публикации: статья → conf 📝",
        "content": "Описание:\nСтратегия по подготовке и публикации статей в профильных конференциях и журналах.\n\nКлючевые навыки:\n• Структура статьи: gap, contribution, setup, baselines, ablation\n• Написание сильного introduction и careful related work\n• Репликабельность: публичные релизы, appendix с hyperparams\n\nТемы / тактика:\n• Выбор площадки: CVPR/ICCV/ECCV, NeurIPS/ICLR, TPAMI/IJCV — в зависимости от темы\n• Бенчмаркинг и репликация существующих методов как baseline\n\nПроцедуры подготовки:\n• Пред-submission checklist: reproducibility, clear figures, tight story\n• Rebuttal practice, презентация/визуализация результатов\n\nКритерии успеха:\n• Peer-review acceptance, citations, влияние на сообщество"
    },
    "S": {
        "title": "Бенчмарки и метрики абляции",
        "content": "Описание:\nФормирование и поддержка стабильной практики бенчмарков и метрик для корректной оценки алгоритмов.\n\nКлючевые навыки:\n• Знание метрик: Chamfer, Earth Mover's Distance, IoU, mAP (3D detection), PSNR/SSIM, LPIPS\n• Статистический анализ результатов: значимость, CI, multiple comparisons\n• Построение ablation studies для демонстрации источников улучшений\n\nТемы / процедуры:\n• Создание leaderboard для своих задач и строгое протоколирование\n• Учет compute/resource constraints при сравнении методов\n\nПрактические проекты:\n• Реализация наборов скриптов для автоматического сбора метрик и визуализаций\n\nКритерии зрелости:\n• Научные публикации с корректно оформленными таблицами и статистикой"
    },
    "R": {
        "title": "MLOps и пайплайны для 3D",
        "content": "Описание:\nИнженерная практика разворачивания, мониторинга и воспроизведения 3D-моделей в продакшне.\n\nКлючевые навыки:\n• Data pipelines: WebDataset/TFRecords, sharding, streaming данных большого объёма\n• Distributed training: DDP, ZeRO, mixed precision (AMP)\n• CI/CD: тестирование моделей, автоматизация релизов\n• Serving: Triton, TorchServe, ONNX runtime, batching, quantization\n\nТемы / технологии:\n• Data versioning (DVC), model registry, experiment tracking (W&B)\n• Monitoring: drift detection, latency/p95, resource metrics\n\nПрактические проекты:\n• Собрать end-to-end pipeline от качалки данных до релиза модели в Triton\n• Настроить автоматическое возобновление обучения при drift\n\nМетрики:\n• Latency, throughput, reproducibility, mean time to recover (MTTR) для моделей"
    },
    "Q": {
        "title": "Продакшн 3D-моделей и оптимизация",
        "content": "Описание:\nОсобенности подготовки 3D-моделей к промышленному использованию: оптимизация latency, memory footprint, robustness.\n\nКлючевые навыки:\n• Модели для inference: pruning, quantization, distillation\n• Оптимизация pipelines: fusing ops, kernel-level ускорения, batching\n• Интеграция с приложениями: real-time рендеринг, AR/VR constraints\n\nТемы / технологии:\n• ONNX export, TensorRT, WebGL / WASM для браузерных демо\n• Edge-deployment: quantized models, low-precision inference\n\nПрактические проекты:\n• Снижение latency в 10× на выбранной задаче при допустимой потере качества\n• Интеграция с front-end демо (WebGL/Unity) для демонстрации в реальном времени\n\nКритерии зрелости:\n• Стабильный инженерный релиз с SLO/SLA, мониторингом и обратной связью"
    },
    "V": {
        "title": "Вклад в OSS и сообщество 🌐",
        "content": "Описание:\nАктивное участие в open-source проектах для роста видимости, установления репутации и коллабораций.\n\nКлючевые навыки:\n• Создание качественных PR: small, well-tested, с описанием и примерами\n• Менторство новых контрибьюторов, ревью кода\n• Организация issues, roadmap, релизов\n\nТемы / активности:\n• Поддержка популярных библиотек (PyTorch3D, Open3D, Kaolin)\n• Проведение воркшопов, туториалов, примеров использования\n\nПрактические цели:\n• Регулярно вносить PRы и отвечать на issue; стать maintainer одного проекта\n\nМетрики:\n• Количество PR/merged PRs, followers, приглашения к соавторству"
    },
    "O": {
        "title": "Сотрудничество и коавторство",
        "content": "Описание:\nРазвитие навыков сотрудничества: как находить соавторов, грамотно распределять вклад и оформлять совместные публикации.\n\nКлючевые навыки:\n• Networking: как находить релевантных коллег и PIs\n• Collaboration workflows: gitflow, shared issue trackers, прозрачные contribution agreements\n• Научная этика: авторство, disclosure, репродукция\n\nТемы / практика:\n• Инициирование совместных mini-projects, обмен кодом и данными\n• Подготовка joint proposals и конспектов работ\n\nКритерии зрелости:\n• Наличие 2–3 соавторских публикаций/проектов; устойчивые профессиональные контакты"
    },
    "T": {
        "title": "Стажировка / визит в 3D-лаб 🏫",
        "content": "Описание:\nЦеленаправленные практики для получения академического/промышленного опыта в профильной лаборатории или R&D отделе.\n\nКлючевые навыки:\n• Подготовка research statement и портфолио\n• Эффективные cold-emails и связи через конференции\n• Работа в исследовательской среде: чтение, обсуждение, кодинг в команде\n\nТактика и цели:\n• Получить internship/visiting researcher позицию в lab с сильным 3D CV фокусом\n• Сотрудничество над joint paper или кодом\n\nМетрики успеха:\n• Принятие в lab, co-authorships, реальные contribution в проектах"
    },
    "U": {
        "title": "Конференции и доклады (CVPR / ICCV)",
        "content": "Описание:\nАктивное участие в профильных конференциях: подготовка докладов, стендов, нетворкинг.\n\nКлючевые навыки:\n• Подготовка strong abstract, poster/oral presentation skills\n• Создание наглядных фигур и видеодемонстраций\n• Реактивное общение: ответы на критику, публикация материалов\n\nПрактические рекомендации:\n• Публиковать work-in-progress в workshops, участвовать в challenges\n• Готовить короткое «elevator pitch» и демо для сети контактов\n\nКритерии зрелости:\n• Регулярные выступления/постеры на топ-конференциях; сформированная сеть коллег"
    },
    "P": {
        "title": "Лидерство и менторство в проектах",
        "content": "Описание:\nНавыки руководителя исследовательской группы и проектного лидера: управление людьми, ресурсами и научным фокусом.\n\nКлючевые навыки:\n• Project management: roadmap, milestones, risk management\n• People management: one-on-ones, code reviews, growth plans\n• Научное руководство: постановка задач, рецензирование идей, критика\n\nТемы / практика:\n• Создание прозрачной структуры задач, распределение ролей и KPIs\n• Менторство джуниоров: код, наука, презентационные навыки\n\nКритерии зрелости:\n• Успешные релизы/публикации под руководством, рост команды, retention членов команды"
    },
    "AA": {
        "title": "Гранты / стипендии и заявки",
        "content": "Описание:\nУмение привлекать внешнее финансирование и гранты — важный ресурс для research-лидера.\n\nКлючевые навыки:\n• Написание grant proposals: clear aims, impact, preliminary data\n• Построение бюджета, timeline, justification\n• Понимание требований фондов и рецензирование предложений\n\nТемы / процессы:\n• Подготовка краткого «one-pager», тезисов и деталей реализации\n• Формирование команды и ролей для заявки\n\nПрактические цели:\n• Подготовить 1–2 competitive proposals для исследовательских фондов/индустрии\n\nМетрики успеха:\n• Успешные гранты/финансирование, число приглашений к коллаборациям"
    },
    "AB": {
        "title": "Кросс-дисц. проекты (робототехника)",
        "content": "Описание:\nПроекты на стыке 3D CV и других дисциплин (робототехника, AR/VR, сенсоры) — расширяют применимость навыков.\n\nКлючевые навыки:\n• Интеграция perception↔control, симуляция до реального мира (sim2real)\n• Работа с ROS, Unity/Unreal, Gazebo, реализация pipeline для робота\n• Multi-sensor fusion: LiDAR+RGB+IMU\n\nТемы / проекты:\n• Навигация/локализация в сложных средах, манипуляция объектов по 3D реконструкции\n• AR приложения с real-time 3D reconstruction\n\nПрактические результаты:\n• Демонстрация системы на роботе/симуляторе, измерение производительности в реальных условиях"
    },
    "Y": {
        "title": "Подготовка к интервью и отклики",
        "content": "Описание:\nСистемная подготовка к интервью на позицию Senior AI Researcher с фокусом на 3D CV.\n\nКлючевые навыки / темы интервью:\n• Research talk: построение compelling story, демонстрация contribution\n• System design: построение scalable 3D pipelines, tradeoffs\n• Coding & algorithms: geometry problems, implementation tasks (PyTorch)\n• Behavioral: leadership, conflict resolution, roadmap vision\n\nПрактическая подготовка:\n• Mock interviews: research presentation + technical Q/A\n• Таблица результатов: common questions, ответы, слабые места\n• Подготовка портфолио/репозитория и короткого видео-демо\n\nМетрики успеха:\n• Прохождение whiteboard/onsite этапов, фидбек интервьюеров"
    },
    "Z": {
        "title": "Senior-AI-исследователь 3D CV 🎯",
        "content": "Описание:\nЦелевая позиция: лидирующая исследовательская роль с доказанным вкладом в 3D CV, опытом публикаций, руководством проектов и вкладом в сообщество.\n\nОжидаемые навыки и компетенции:\n• Глубокая экспертиза в 3D-репрезентациях и продвинутых архитектурах (NeRF, SE(3)-equivariant)\n• Публичные публикации в топ-конференциях и релизы кода/датасетов\n• Навыки руководства: создание roadmap, менторство, защита грантов\n• Инженерные способности: деплой моделей, оптимизация для реального использования\n\nРоли и обязанности:\n• Ведение исследований и стратегическое планирование направления\n• Курирование и ревью исследований, codebase, mentoring\n• Представление группы на конференциях и взаимодействие с индустрией\n\nКритерии достижения цели:\n• Наличие нескольких high-impact публикаций и устойчивого портфолио\n• Успешный опыт руководства проектами и/или командой\n• Регулярный вклад в OSS/сообщество, приглашения к коллаборациям\n\nПлан устойчивого развития после достижения роли:\n• Поддерживать активную публикационную и репозитную практику\n• Продолжать расширять cross-disciplinary связи и практические industrial кейсы"
    }
}
MERMAID_CODE = """
flowchart TD
A["Middle<br>NLP-инженер<br>😎"]
B["Крепкие<br>Математика<br>и оптимизация📐"]
C["3D<br>Математика<br>& Трансформы"]
D["Компьютерная<br>Графика<br>и рендеринг"]
J["Архитектуры<br>виз. моделей<br>(CNN / ViT)"]
I["Трансфер<br>навыков из NLP<br>в 3D"]
E["Типы 3D<br>данных:<br>PointCloud / Mesh"]
F["3D-DL<br>Модели<br>(PointNet, DGCNN)"]
H["MVS / SLAM<br>и геометрия<br>съёмки"]
G["Нейро-рендеринг<br>и NeRF"]
W["Продвинутые<br>техники:<br>дифференц.рендер"]
K["Open-source<br>реализации<br>микропроектов"]
L["Портфолио:<br>3–4 крупных<br>проекта ⭐"]
AC["Релизы кода<br>и датасетов<br>(репозиторий)"]
X["Репликация<br>SoTA<br>и репродукция"]
M["Исследовательские<br>навыки:<br>литература, репродукция"]
N["Публикации:<br>статья → conf<br>📝"]
S["Бенчмарки<br>и метрики<br>абляции"]
R["MLOps<br>и пайплайны<br>для 3D"]
Q["Продакшн<br>3D-моделей<br>и оптимизация"]
V["Вклад в OSS<br>и сообщество<br>🌐"]
O["Сотрудничество<br>и коавторство"]
T["Стажировка / визит<br>в 3D-лаб<br>🏫"]
U["Конференции<br>и доклады<br>(CVPR / ICCV)"]
P["Лидерство<br>и менторство<br>в проектах"]
AA["Гранты / стипендии<br>и заявки"]
AB["Кросс-дисц.<br>проекты<br>(робототехника)"]
Y["Подготовка<br>к интервью<br>и отклики"]
Z["Senior-AI-исследователь<br>3D CV 🎯"]

%% Связи
A --> B
A --> I
A --> K

B --> C
B --> D
B --> J

C --> E
D --> E
E --> F
J --> F
I --> F

C --> H
D --> H
E --> H

F --> G
F --> W
F --> X

G --> W
G --> AB

K --> L
K --> X
K --> V

L --> AC
L --> T
L --> P

AC --> V

X --> M
X --> S
X --> N

M --> N
N --> U
N --> O
N --> AA

V --> O
T --> O

O --> P

S --> Q
R --> Q

Q --> P
Q --> Y

P --> Y

U --> Y

W --> N

AA --> Y

AB --> O

Y --> Z
P --> Z
U --> Z
N --> Z
Q --> Z

%% Стили (каждый узел отдельно)
style A fill:#0d9488,stroke:#065f46,stroke-width:2px,color:#ffffff
style Z fill:#0d9488,stroke:#065f46,stroke-width:2px,color:#ffffff

%% Фундамент (синий)
style B fill:#0369a1,stroke:#064e78,stroke-width:2px,color:#ffffff
style C fill:#0369a1,stroke:#064e78,stroke-width:2px,color:#ffffff
style D fill:#0369a1,stroke:#064e78,stroke-width:2px,color:#ffffff
style J fill:#0369a1,stroke:#064e78,stroke-width:2px,color:#ffffff

%% 3D и исследовательские модели (фиолет)
style E fill:#7c3aed,stroke:#5b21b6,stroke-width:2px,color:#ffffff
style F fill:#7c3aed,stroke:#5b21b6,stroke-width:2px,color:#ffffff
style G fill:#7c3aed,stroke:#5b21b6,stroke-width:2px,color:#ffffff
style H fill:#7c3aed,stroke:#5b21b6,stroke-width:2px,color:#ffffff
style W fill:#7c3aed,stroke:#5b21b6,stroke-width:2px,color:#ffffff
style X fill:#7c3aed,stroke:#5b21b6,stroke-width:2px,color:#ffffff

%% Инженерия и продакшн (зелёный)
style K fill:#16a34a,stroke:#0f7a35,stroke-width:2px,color:#ffffff
style L fill:#16a34a,stroke:#0f7a35,stroke-width:2px,color:#ffffff
style AC fill:#16a34a,stroke:#0f7a35,stroke-width:2px,color:#ffffff
style Q fill:#16a34a,stroke:#0f7a35,stroke-width:2px,color:#ffffff
style R fill:#16a34a,stroke:#0f7a35,stroke-width:2px,color:#ffffff
style S fill:#16a34a,stroke:#0f7a35,stroke-width:2px,color:#ffffff

%% Исследовательская ветвь / публикации (тёмно-фиолет)
style M fill:#6d28d9,stroke:#4c1d95,stroke-width:2px,color:#ffffff
style N fill:#6d28d9,stroke:#4c1d95,stroke-width:2px,color:#ffffff
style U fill:#6d28d9,stroke:#4c1d95,stroke-width:2px,color:#ffffff
style AA fill:#6d28d9,stroke:#4c1d95,stroke-width:2px,color:#ffffff

%% Сообщество и сеть (оранжевый)
style V fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#000000
style O fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#000000
style T fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#000000
style P fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#000000
style AB fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#000000

%% Кандидатская стадия / подготовка к роли (золотой)
style Y fill:#f97316,stroke:#7c2d0a,stroke-width:2px,color:#ffffff
"""

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/diagram", response_class=HTMLResponse)
async def diagram_page(request: Request):
    # Отдаём отдельную страницу (на случай прямого перехода)

    svg_content = render_mermaid_to_svg(MERMAID_CODE)
    descriptions_json = json.dumps(BLOCK_DESCRIPTIONS, ensure_ascii=False)
    return templates.TemplateResponse("diagram.html", {
        "request": request,
        "svg_content": svg_content,
        "descriptions_json": descriptions_json
    })


@app.get("/diagram_data")
async def diagram_data():
    # Возвращаем SVG + описания как JSON (для загрузки на главной)
    svg_content = render_mermaid_to_svg(MERMAID_CODE)
    return JSONResponse({
        "svg_content": svg_content,
        "descriptions": BLOCK_DESCRIPTIONS
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)