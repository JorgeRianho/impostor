FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Europe/Madrid

# =========================================
# Instalación de dependencias
# =========================================
RUN apt-get update && apt-get install -y \
    python3 python3-pip python3-setuptools git curl unzip zip openjdk-17-jdk \
    build-essential libffi-dev libssl-dev libsqlite3-dev libjpeg-dev \
    libfreetype6-dev pkg-config libgl1-mesa-dev xclip x11-utils \
    && rm -rf /var/lib/apt/lists/*

# =========================================
# Crear usuario no root
# =========================================
RUN useradd -ms /bin/bash user
USER user
WORKDIR /home/user/app
ENV HOME=/home/user
ENV ANDROIDSDK_ROOT=$HOME/android-sdk
ENV ANDROIDNDK_ROOT=$ANDROIDSDK_ROOT/ndk/25.2.9519653
ENV BUILD_DIR=$HOME/.buildozer
ENV PATH=$HOME/.local/bin:$ANDROIDSDK_ROOT/cmdline-tools/latest/bin:$ANDROIDNDK_ROOT:$PATH

# =========================================
# Instalar Buildozer y librerías Python
# =========================================
RUN pip3 install --upgrade pip
RUN pip3 install buildozer "cython==0.29.36"

# =========================================
# Crear directorios
# =========================================
RUN mkdir -p $BUILD_DIR
RUN mkdir -p $ANDROIDSDK_ROOT/cmdline-tools

# =========================================
# Descargar Android SDK command-line tools
# =========================================
RUN curl -o sdk.zip https://dl.google.com/android/repository/commandlinetools-linux-9477386_latest.zip && \
    unzip sdk.zip -d $ANDROIDSDK_ROOT/cmdline-tools && \
    mv $ANDROIDSDK_ROOT/cmdline-tools/cmdline-tools $ANDROIDSDK_ROOT/cmdline-tools/latest && \
    rm sdk.zip

# =========================================
# Aceptar licencias y descargar plataformas/NDK
# =========================================
RUN yes | sdkmanager --sdk_root=$ANDROIDSDK_ROOT --licenses

# Instalar herramientas necesarias
RUN sdkmanager --sdk_root=$ANDROIDSDK_ROOT "platform-tools" \
    "platforms;android-35" \
    "build-tools;35.0.0" \
    "ndk;25.2.9519653"
CMD ["bash"]
