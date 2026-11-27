# Example: Composer installs PHPUnit in a separate stage, the final image keeps only PHP and vendor/
FROM composer:2.8.3 AS deps
WORKDIR /deps
COPY composer.json .
RUN composer install --no-interaction --no-progress

FROM php:8.3.14-cli
COPY --from=deps /deps/vendor /deps/vendor
WORKDIR /exercise
