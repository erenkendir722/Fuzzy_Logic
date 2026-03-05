# Kurulum Talimatları / Installation Instructions

## macOS Kurulumu / macOS Installation

macOS'ta Python paketleri sistem tarafından yönetildiği için virtual environment kullanmanız önerilir.
On macOS, since Python packages are managed by the system, using a virtual environment is recommended.

### Adım 1: Virtual Environment Oluştur / Step 1: Create a Virtual Environment

Terminal'de proje dizinine gidin ve şu komutu çalıştırın:
Navigate to the project directory in Terminal and run the following command:

```bash
python3 -m venv venv
```

### Adım 2: Virtual Environment'ı Aktif Et / Step 2: Activate the Virtual Environment

```bash
source venv/bin/activate
```

Başarılı olduğunda terminal prompt'unuzda `(venv)` görünecektir.
When successful, you will see `(venv)` in your terminal prompt.

### Adım 3: Gerekli Paketleri Yükle / Step 3: Install Required Packages

```bash
pip install -r requirements.txt
```

### Adım 4: Programı Çalıştır / Step 4: Run the Program

```bash
python3 codes/main.py
```

### Virtual Environment'tan Çıkış / Exiting the Virtual Environment

İşiniz bittiğinde virtual environment'tan çıkmak için:
When you are done, to exit the virtual environment:

```bash
deactivate
```

## Windows Kurulumu / Windows Installation

Windows kullanıcıları için kurulum adımları şu şekildedir:
Installation steps for Windows users are as follows:

### Adım 1: Virtual Environment Oluştur / Step 1: Create a Virtual Environment

Komut İstemi (CMD) veya PowerShell açın ve proje dizinine gidin:
Open Command Prompt (CMD) or PowerShell and navigate to the project directory:

```bash
python -m venv venv
```

### Adım 2: Virtual Environment'ı Aktif Et / Step 2: Activate the Virtual Environment

CMD:
```bash
venv\Scripts\activate
```

PowerShell:
```bash
.\venv\Scripts\activate
```

### Adım 3: Gerekli Paketleri Yükle / Step 3: Install Required Packages

```bash
pip install -r requirements.txt
```

### Adım 4: Programı Çalıştır / Step 4: Run the Program

```bash
python codes/main.py
```

## Alternatif: Sistem Genelinde Kurulum / Alternative: System-Wide Installation

Eğer virtual environment kullanmak istemiyorsanız:
If you do not want to use a virtual environment:

```bash
pip3 install --break-system-packages -r requirements.txt
python3 codes/main.py
```

**Uyarı / Warning:** Bu yöntem sistem Python kurulumunu etkileyebilir. Virtual environment kullanmanız önerilir. This method may affect your system Python installation. Using a virtual environment is recommended.
