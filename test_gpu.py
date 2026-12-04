import torch

print("Видеокарта доступна:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("Модель видеокарты:", torch.cuda.get_device_name(0))
