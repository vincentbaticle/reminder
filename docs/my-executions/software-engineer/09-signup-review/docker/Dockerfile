FROM php:8.3.14-cli
RUN apt-get update && apt-get install -y --no-install-recommends unzip && rm -rf /var/lib/apt/lists/*
COPY --from=composer:2.8.4 /usr/bin/composer /usr/bin/composer
WORKDIR /deps
RUN composer require --no-interaction --no-progress phpunit/phpunit:11.5.1 symfony/http-foundation:7.2.0
WORKDIR /work
