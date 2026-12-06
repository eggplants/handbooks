# Providers and modules

A Terraform provider holds the resource types and their settings as a schema for each provider. To use those resources from a `cdktn` application, you need classes that match the schema. There is a typed class for each resource and data source: the `File` class for `local_file`, the `StringResource` class for `random_string`, and so on. Because of these classes, you find a wrong setting name or type while you are writing the code.

There are two ways to get these classes. One is to install a prebuilt package that the `cdktn` team publishes on npm for each provider (such as `@cdktn/provider-local`). The other is to let `cdktn get` fetch the schema of the provider written in `cdktf.json` from the registry and generate code in `.gen/`.

![A prebuilt package comes from npm. For a provider with no prebuilt package, `cdktn get` generates code from the registry's schema.](../images/provider-bindings.svg)

`cdktn provider add` decides which of the two to use. If a prebuilt package exists, it installs that. If not, it adds the provider to `cdktf.json` and runs `cdktn get`. For modules, there is no mechanism that distributes prebuilt packages, so you write them in `terraformModules` in `cdktf.json` and generate them with `cdktn get`.
