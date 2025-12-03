import trafilatura as tf

download_data = tf.fetch_url("https://techcrunch.com/2025/12/02/openai-slammed-for-app-suggestions-that-looked-like-ads/")
data = tf.extract(download_data)
print(download_data)