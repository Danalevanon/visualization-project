#Escapism Sells: Viewers Prefer Extraordinary Stories Over Real Life ones

import pandas as pd
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageOps
from wordcloud import WordCloud, STOPWORDS
from collections import Counter

# File paths
path_high_roi_mask = "victory.jpg"
path_low_roi_mask = "loser.jpg"
path_csv = "final_project_data_ready.csv"


# Color functions for word clouds
def success_color_func(word, font_size, position, orientation, random_state=None, **kwargs):
    return "hsl(%d, 80%%, %d%%)" % (np.random.randint(100, 140), np.random.randint(25, 45))


def failure_color_func(word, font_size, position, orientation, random_state=None, **kwargs):
    return "hsl(%d, 90%%, %d%%)" % (np.random.randint(0, 15), np.random.randint(30, 50))


# Load and prepare mask image
def load_and_resize_mask(image_path, target_size=(1000, 1000)):
    img = Image.open(image_path)

    if img.mode != 'RGB':
        img = img.convert('RGB')

    inverted = ImageOps.invert(img)
    bbox = inverted.getbbox()
    if bbox:
        img = img.crop(bbox)

    max_dim = max(img.size)
    square_img = Image.new('RGB', (max_dim, max_dim), (255, 255, 255))
    left = (max_dim - img.size[0]) // 2
    top = (max_dim - img.size[1]) // 2
    square_img.paste(img, (left, top))
    img = square_img

    img = img.resize(target_size, Image.LANCZOS)

    bg = Image.new('RGB', img.size, (255, 255, 255))
    if img.mode == 'RGBA':
        bg.paste(img, mask=img.split()[3])
    else:
        bg.paste(img)

    mask = np.array(bg)
    mask[mask > 200] = 255
    mask[mask <= 200] = 0
    return mask


# Load data
df_raw = pd.read_csv(path_csv, low_memory=False)

mask_high_roi = load_and_resize_mask(path_high_roi_mask)
mask_low_roi = load_and_resize_mask(path_low_roi_mask)

# ROI filtering
df_clean = df_raw.dropna(subset=['overview', 'budget', 'revenue'])
df_clean = df_clean[df_clean['budget'] > 10000]
df_clean['ROI'] = (df_clean['revenue'] - df_clean['budget']) / df_clean['budget']

if 'movieId' in df_clean.columns:
    df_movies = df_clean.drop_duplicates(subset=['movieId'])
else:
    df_movies = df_clean.drop_duplicates(subset=['title'])

q_high = df_movies['ROI'].quantile(0.90)
q_low = df_movies['ROI'].quantile(0.10)

df_high_roi = df_movies[df_movies['ROI'] >= q_high]
df_low_roi = df_movies[df_movies['ROI'] <= q_low]

# Stopwords
base_stopwords = set(STOPWORDS)
base_stopwords.update(
    ["movie", "film", "story", "one", "find", "will", "show", "way", "life", "character", "back",
     "two", "make", "also", "many", "see", "time", "go", "new", "world", "take", "year", "years", "three"]
)

additional_stopwords = [
    "makes", "named", "along", "around", "using", "getting", "thing",
    "take", "takes", "taking", "made", "make", "place", "set", "go",
    "goes", "back", "come", "comes", "see", "sees", "use", "turn",
    "returns", "find", "finds", "try", "tries", "true", "tell", "tells", "los",
    "decides", "become", "becomes", "living", "lives", "help", "helps", "bond", "james", "things", "america"
]
base_stopwords.update(additional_stopwords)


# Text processing
def process_text_to_counts(text_series):
    all_text = " ".join(text_series.astype(str)).lower()
    words = [''.join(e for e in w if e.isalpha()) for w in all_text.split()]
    clean_words = [w for w in words if len(w) > 2 and w not in base_stopwords]
    return Counter(clean_words)


counts_high = process_text_to_counts(df_high_roi['overview'])
counts_low = process_text_to_counts(df_low_roi['overview'])

total_high = sum(counts_high.values())
total_low = sum(counts_low.values())

final_dict_high = {}
final_dict_low = {}
all_words = set(counts_high.keys()) | set(counts_low.keys())

for word in all_words:
    if (counts_high.get(word, 0) + counts_low.get(word, 0)) < 10:
        continue

    freq_in_high = counts_high.get(word, 0) / total_high
    freq_in_low = counts_low.get(word, 0) / total_low
    ratio_threshold = 1.5

    if freq_in_high > ratio_threshold * freq_in_low:
        final_dict_high[word] = counts_high[word]
    elif freq_in_low > ratio_threshold * freq_in_high:
        final_dict_low[word] = counts_low[word]


# Word clouds
wc_kwargs = {
    'background_color': "white",
    'contour_width': 1,
    'max_words': 60,
    'min_font_size': 16,
    'random_state': 42
}

wc_high = WordCloud(mask=mask_high_roi, contour_color='darkgreen', **wc_kwargs).generate_from_frequencies(final_dict_high)
wc_low = WordCloud(mask=mask_low_roi, contour_color='darkred', **wc_kwargs).generate_from_frequencies(final_dict_low)


# Plot
fig, axes = plt.subplots(1, 2, figsize=(22, 13))

main_title_text = "Escapism Sells: Viewers Prefer Extraordinary Stories Over Real Life ones"
subtitle_text = "Distinctive vocabulary in High-ROI vs. Low-ROI movie summaries"

fig.suptitle(main_title_text, fontsize=22, fontweight='bold', color='#222222', y=0.95)
fig.text(0.5, 0.85, subtitle_text, ha='center', fontsize=18, color='#555555')

axes[0].imshow(wc_high.recolor(color_func=success_color_func), interpolation="bilinear")
axes[0].set_title("Money Makers", fontsize=22, fontweight='bold', color='darkgreen', pad=20)

zoom_margin = 30
axes[0].set_xlim(zoom_margin, 1000 - zoom_margin)
axes[0].set_ylim(1000 - zoom_margin, zoom_margin)
axes[0].axis("off")

axes[1].imshow(wc_low.recolor(color_func=failure_color_func), interpolation="bilinear")
axes[1].set_title("Box Office Flops", fontsize=22, fontweight='bold', color='darkred', pad=20)
axes[1].axis("off")

plt.tight_layout(pad=4, rect=[0, 0, 1, 0.85])
plt.show()
